#!/usr/bin/env python3
"""Zero-dependency static pre-flight scanner for Google Play & Apple App Store compliance."""

from __future__ import annotations

import argparse
import json
import re
import struct
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

IGNORE_DIRS = {
    ".git",
    "node_modules",
    "Library",
    "Temp",
    "Obj",
    "Build",
    "Builds",
    "build",
    ".gradle",
    ".dart_tool",
    "Pods",
    "DerivedData",
    "__pycache__",
}

RESTRICTED_PERMISSIONS = {
    "android.permission.READ_MEDIA_IMAGES": "Restricted since May 28, 2025. Use Android Photo Picker for one-off selection.",
    "android.permission.READ_MEDIA_VIDEO": "Restricted since May 28, 2025. Use Android Photo Picker for one-off selection.",
    "android.permission.ACCESS_BACKGROUND_LOCATION": "Requires core-functionality justification, prominent disclosure, and video demo.",
    "android.permission.READ_SMS": "Restricted mostly to default SMS handler.",
    "android.permission.SEND_SMS": "Restricted mostly to default SMS handler.",
    "android.permission.READ_CALL_LOG": "Restricted mostly to default phone handler; use SMS Retriever API for OTP.",
    "android.permission.SCHEDULE_EXACT_ALARM": "Restricted to exact-timing core apps (alarms, timers, calendars).",
    "android.permission.USE_EXACT_ALARM": "Restricted to exact-timing core apps (alarms, timers, calendars).",
    "com.google.android.gms.permission.AD_ID": "If targeting Children-only (Families Policy), strip AD_ID with tools:node=\"remove\".",
}

COUNTRY_ADVISORIES = {
    "CN": "China (Mainland): Requires MIIT ICP Filing (ALL apps on iOS China) + NPPA ISBN license (games) + CAC AI / Security Assessment. Exclude CN unless working with a licensed local Chinese partner.",
    "VN": "Vietnam: Decree 147/2024/ND-CP requires ABEI/MIC game license via a local Vietnamese publisher for ALL games. Exclude VN for games unless licensed.",
    "BE": "Belgium: Paid randomized loot boxes are treated as illegal gambling. Disable via geo-flag or exclude BE.",
    "NL": "Netherlands: Strict gambling enforcement on paid randomized loot boxes. Disable via geo-flag or exclude NL.",
    "AU": "Australia: Paid loot boxes require minimum M (15+) rating; simulated gambling forces R18+.",
    "US": "United States: COPPA (<13), CCPA/CPRA opt-out, and state age-verification laws (TX SB 2420, UT, LA, CA, AL) -> honor Play Age Signals API & Apple age-range signals.",
    "EU": "EU/EEA: EU DSA Trader Status mandatory, GDPR, EU DMA, and Google UMP (TCF v2.2) + in-game Privacy Options button if serving ads.",
    "UK": "United Kingdom: UK Online Safety Act (Ofcom) requires effective age assurance for 18+/UGC (no weak birthdate-only gate) + UK GDPR + UMP.",
    "JP": "Japan: Kompu Gacha ('complete set' gacha) is illegal; MSCA (late 2025) allows alt stores/billing; Funds Settlement Act applies if unused paid currency > JPY 10M.",
    "KR": "South Korea: GRAC age rating mapping (GRAC-19 adult gate) + statutory exact loot box drop-rate disclosure + Telecom Business Act alt billing.",
    "IN": "India: DPDP Act privacy compliance, RBI recurring e-mandate (use native Play/Apple billing), and state-level RMG bans.",
    "BR": "Brazil: LGPD data protection compliance and ClassInd age rating.",
    "SA": "Saudi Arabia / GCC: GAMR age rating and strict cultural/gambling/explicit content compliance.",
    "TR": "Turkey: KVKK (Aydinlatma Metni & Acik Riza) if targeting TR; file W-8BEN / W-8BEN-E (non-US devs) before monetizing to avoid 30% US withholding.",
    "RU": "Russia / Belarus: Paid apps, IAPs, and payouts are suspended on Google Play and Apple App Store.",
}

LOCALE_TO_COUNTRY = {
    "zh": "CN",
    "zh-cn": "CN",
    "zh-hans": "CN",
    "vi": "VN",
    "ja": "JP",
    "ko": "KR",
    "tr": "TR",
    "pt-br": "BR",
    "ar": "SA",
    "ru": "RU",
    "nl": "NL",
    "fr-be": "BE",
    "nl-be": "BE",
    "hi": "IN",
}

TEXT_EXTS = {".gradle", ".kts", ".xml", ".plist", ".pbxproj", ".entitlements", ".json", ".yaml", ".yml", ".swift", ".m", ".mm", ".kt", ".java", ".cs", ".ts", ".tsx", ".js", ".dart"}


@dataclass
class Finding:
    level: str  # FAIL | WARN | PASS | INFO
    platform: str  # android | ios | cross
    rule: str
    message: str
    file: str = ""


def iter_files(root: Path):
    for p in root.rglob("*"):
        if any(part in IGNORE_DIRS for part in p.parts):
            continue
        if p.is_file():
            yield p


def safe_read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def scan_android(root: Path, files: list[Path], findings: list[Finding]) -> bool:
    gradle_files = [f for f in files if f.name in {"build.gradle", "build.gradle.kts", "gradle.properties"}]
    manifests = [f for f in files if f.name == "AndroidManifest.xml"]
    if not gradle_files and not manifests:
        return False

    found_target_sdk = False
    found_billing = False
    found_arm64 = False

    for gf in gradle_files:
        rel = str(gf.relative_to(root))
        txt = safe_read(gf)

        for m in re.finditer(r"\btargetSdk(?:Version)?\s*(?:=|\s)\s*(\d+)", txt):
            found_target_sdk = True
            api = int(m.group(1))
            if api < 36:
                findings.append(Finding("FAIL", "android", "TARGET_API_36", f"targetSdk is {api}; phones/tablets require API 36+ (effective Aug 31, 2026).", rel))
            else:
                findings.append(Finding("PASS", "android", "TARGET_API_36", f"targetSdk is {api} (>= 36).", rel))

        for m in re.finditer(r"com\.android\.billingclient:billing(?:-[a-z]+)?:(\d+)\.(\d+)", txt):
            found_billing = True
            major, minor = int(m.group(1)), int(m.group(2))
            if major < 7:
                findings.append(Finding("FAIL", "android", "BILLING_VERSION", f"Play Billing Library {major}.{minor} is deprecated and blocked.", rel))
            elif major == 7:
                findings.append(Finding("WARN", "android", "BILLING_VERSION", f"Play Billing Library {major}.{minor} reached deadline Aug 31, 2026 (extension Nov 1, 2026); upgrade to v8+.", rel))
            else:
                findings.append(Finding("PASS", "android", "BILLING_VERSION", f"Play Billing Library {major}.{minor} is current.", rel))

        if "arm64-v8a" in txt:
            found_arm64 = True

    if gradle_files and not found_target_sdk:
        findings.append(Finding("WARN", "android", "TARGET_API_UNKNOWN", "Could not detect numeric targetSdk in Gradle files; verify API 36+ manually."))
    if found_arm64:
        findings.append(Finding("PASS", "android", "ARM64", "Found arm64-v8a ABI filter/reference."))

    for mf in manifests:
        rel = str(mf.relative_to(root))
        txt = safe_read(mf)
        for perm, note in RESTRICTED_PERMISSIONS.items():
            if perm in txt and 'tools:node="remove"' not in txt:
                lvl = "INFO" if perm.endswith("AD_ID") else "WARN"
                findings.append(Finding(lvl, "android", f"PERM_{perm.split('.')[-1]}", f"{perm} declared. {note}", rel))

        if "<service" in txt and "foregroundService" in txt.lower() and "foregroundServiceType" not in txt:
            findings.append(Finding("WARN", "android", "FGS_TYPE", "Foreground service mention without android:foregroundServiceType attribute.", rel))

        if 'usesCleartextTraffic="true"' in txt:
            findings.append(Finding("WARN", "android", "CLEARTEXT_HTTP", 'android:usesCleartextTraffic="true" allows insecure HTTP; prefer HTTPS/TLS.', rel))

    return True


def scan_ios(root: Path, files: list[Path], findings: list[Finding]) -> bool:
    info_plists = [f for f in files if f.name == "Info.plist"]
    pbxprojs = [f for f in files if f.name == "project.pbxproj"]
    privacy_manifests = [f for f in files if f.name == "PrivacyInfo.xcprivacy"]
    if not info_plists and not pbxprojs and not privacy_manifests:
        return False

    if privacy_manifests:
        findings.append(Finding("PASS", "ios", "PRIVACY_MANIFEST", f"Found {len(privacy_manifests)} PrivacyInfo.xcprivacy file(s).", str(privacy_manifests[0].relative_to(root))))
    else:
        findings.append(Finding("FAIL", "ios", "PRIVACY_MANIFEST", "No PrivacyInfo.xcprivacy found. Required for app & Required Reason APIs (ITMS-91053 / ITMS-91061)."))

    for plist in info_plists:
        rel = str(plist.relative_to(root))
        txt = safe_read(plist)
        if "ITSAppUsesNonExemptEncryption" in txt:
            findings.append(Finding("PASS", "ios", "EXPORT_COMPLIANCE", "ITSAppUsesNonExemptEncryption is declared.", rel))
        else:
            findings.append(Finding("WARN", "ios", "EXPORT_COMPLIANCE", "ITSAppUsesNonExemptEncryption missing in Info.plist (triggers manual prompt on every build).", rel))

        for m in re.finditer(r"<key>(NS[A-Za-z]+UsageDescription)</key>\s*<string>(.*?)</string>", txt, re.DOTALL):
            key, val = m.group(1), m.group(2).strip()
            if len(val) < 15 or re.fullmatch(r"(app needs .*|needed for app|camera|photos|tracking)", val, re.IGNORECASE):
                findings.append(Finding("WARN", "ios", "PURPOSE_STRING", f"{key} looks too generic or short: \"{val}\".", rel))

        if re.search(r"<key>NSAllowsArbitraryLoads</key>\s*<true/>", txt):
            findings.append(Finding("WARN", "ios", "ATS_ARBITRARY_LOADS", "NSAllowsArbitraryLoads is true in Info.plist; Apple prefers HTTPS/ATS without global exemptions.", rel))

    for pbx in pbxprojs:
        rel = str(pbx.relative_to(root))
        txt = safe_read(pbx)
        if re.search(r"ENABLE_BITCODE\s*=\s*YES", txt):
            findings.append(Finding("WARN", "ios", "BITCODE", "ENABLE_BITCODE = YES found; bitcode is deprecated and should be NO.", rel))

    # Check deprecated UIWebView usage in source files
    code_hits = []
    for f in files:
        if f.suffix in {".swift", ".m", ".mm", ".h"} and "UIWebView" in safe_read(f):
            code_hits.append(str(f.relative_to(root)))
    if code_hits:
        findings.append(Finding("FAIL", "ios", "UIWEBVIEW", f"Deprecated UIWebView reference found in {len(code_hits)} file(s): {', '.join(code_hits[:3])}."))

    return True


def scan_unity(root: Path, findings: list[Finding]) -> bool:
    settings = root / "ProjectSettings" / "ProjectSettings.asset"
    if not settings.exists():
        return False
    txt = safe_read(settings)
    rel = str(settings.relative_to(root))
    m_api = re.search(r"AndroidTargetSdkVersion:\s*(\d+)", txt)
    if m_api:
        api = int(m_api.group(1))
        if api != 0 and api < 36:
            findings.append(Finding("FAIL", "android", "UNITY_TARGET_API", f"Unity AndroidTargetSdkVersion is {api}; update to 36 (or 0 = highest installed >= 36).", rel))
        else:
            findings.append(Finding("PASS", "android", "UNITY_TARGET_API", f"Unity AndroidTargetSdkVersion is {api}.", rel))
    m_backend = re.search(r"scriptingBackend:\s*\n\s*Android:\s*(\d+)", txt)
    if m_backend and m_backend.group(1) == "0":
        findings.append(Finding("FAIL", "android", "UNITY_IL2CPP", "Unity Android Scripting Backend appears to be Mono (0); switch to IL2CPP (1) for mandatory 64-bit ARM64 builds.", rel))
    m_arch = re.search(r"AndroidTargetArchitectures:\s*(\d+)", txt)
    if m_arch:
        arch_mask = int(m_arch.group(1))
        if (arch_mask & 2) == 0:
            findings.append(Finding("FAIL", "android", "UNITY_ARM64", f"Unity AndroidTargetArchitectures bitmask ({arch_mask}) does not include ARM64.", rel))
        else:
            findings.append(Finding("PASS", "android", "UNITY_ARM64", "Unity AndroidTargetArchitectures includes ARM64.", rel))
    if "iOS" in txt and "cameraUsageDescription: ''" in txt:
        findings.append(Finding("INFO", "ios", "UNITY_IOS_DESC", "Verify iOS Usage Descriptions in Unity Player Settings if camera/mic/location are used.", rel))
    return True


def detect_cross_platform(root: Path, findings: list[Finding]) -> list[str]:
    stacks = []
    if (root / "pubspec.yaml").exists():
        stacks.append("flutter")
    pkg = root / "package.json"
    if pkg.exists():
        txt = safe_read(pkg)
        if '"expo"' in txt:
            stacks.append("expo")
        if '"react-native"' in txt:
            stacks.append("react-native")
    if stacks:
        findings.append(Finding("INFO", "cross", "FRAMEWORK_DETECT", f"Detected cross-platform stack: {', '.join(stacks)}. Verify generated native manifests/plists after prebuild."))
    return stacks


def scan_regional_and_policy_signals(
    root: Path,
    files: list[Path],
    findings: list[Finding],
    requested_countries: list[str],
) -> None:
    has_ad_sdk = False
    has_ump_cmp = False
    has_ai_api = False
    has_lootbox = False
    detected_countries: set[str] = set()

    ad_re = re.compile(r"(googlemobileads|com\.google\.android\.gms:play-services-ads|applovin|ironsource|levelplay|unityads)", re.IGNORECASE)
    ump_re = re.compile(r"(usermessagingplatform|com\.google\.android\.ump|consentinformation|tcstring)", re.IGNORECASE)
    ai_re = re.compile(r"(api\.openai\.com|generativelanguage\.googleapis\.com|api\.anthropic\.com)", re.IGNORECASE)
    loot_re = re.compile(r"\b(lootbox|loot_box|gacha|mystery_box)\b", re.IGNORECASE)

    for f in files:
        # Detect localized resource folders (Android values-XX, iOS XX.lproj)
        for part in f.parts:
            low = part.lower()
            if low.startswith("values-"):
                code = low[len("values-"):].replace("-r", "-")
                if code in LOCALE_TO_COUNTRY:
                    detected_countries.add(LOCALE_TO_COUNTRY[code])
            elif low.endswith(".lproj"):
                code = low[:-len(".lproj")]
                if code in LOCALE_TO_COUNTRY:
                    detected_countries.add(LOCALE_TO_COUNTRY[code])

        if f.suffix.lower() not in TEXT_EXTS:
            continue
        if f.stat().st_size > 1_000_000:
            continue
        txt = safe_read(f)
        if not has_ad_sdk and ad_re.search(txt):
            has_ad_sdk = True
        if not has_ump_cmp and ump_re.search(txt):
            has_ump_cmp = True
        if not has_ai_api and ai_re.search(txt):
            has_ai_api = True
        if not has_lootbox and loot_re.search(txt):
            has_lootbox = True

    if has_ad_sdk and not has_ump_cmp:
        findings.append(Finding("WARN", "cross", "EEA_UMP_CMP", "Ad SDK detected without Google UMP / CMP reference. Required for EEA/UK/CH (IAB TCF v2.2) + in-game Privacy Options button + app-ads.txt."))
    elif has_ad_sdk and has_ump_cmp:
        findings.append(Finding("PASS", "cross", "EEA_UMP_CMP", "Ad SDK and UMP/CMP consent reference detected. Verify in-game Privacy Options button & app-ads.txt."))

    if has_ai_api:
        findings.append(Finding("WARN", "cross", "AI_CONTENT_POLICY", "Third-party AI API endpoint detected. Verify Apple 5.1.1(i) explicit user consent, Google Play in-app AI reporting/moderation, and China CAC filing (or exclude CN)."))

    if has_lootbox:
        findings.append(Finding("WARN", "cross", "LOOTBOX_GLOBAL", "Loot box / gacha keyword detected. Verify exact pre-purchase odds (Global & KR law), Australia M (15+), Japan Kompu Gacha ban, and BE/NL geo-disable or exclusion."))

    if requested_countries:
        if "ALL" in requested_countries or "GLOBAL" in requested_countries:
            targets = list(COUNTRY_ADVISORIES.keys())
        else:
            targets = [c for c in requested_countries if c in COUNTRY_ADVISORIES]
    else:
        targets = sorted(detected_countries)

    for code in targets:
        findings.append(Finding("INFO", "cross", f"COUNTRY_{code}", COUNTRY_ADVISORIES[code]))


def inspect_png(path: Path) -> tuple[int, int, bool] | None:
    """Return (width, height, has_alpha) for a PNG file using stdlib only."""
    try:
        with path.open("rb") as fh:
            header = fh.read(26)
        if len(header) < 26 or header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
            return None
        width, height = struct.unpack(">II", header[16:24])
        color_type = header[25]
        # PNG color types with alpha channel: 4 (grayscale+alpha), 6 (RGBA)
        has_alpha = color_type in (4, 6)
        return width, height, has_alpha
    except OSError:
        return None


def inspect_jpeg(path: Path) -> tuple[int, int] | None:
    """Return (width, height) for a JPEG file using stdlib only."""
    try:
        with path.open("rb") as fh:
            if fh.read(2) != b"\xff\xd8":
                return None
            while True:
                marker = fh.read(2)
                if len(marker) < 2:
                    return None
                while marker[0] != 0xFF:
                    marker = marker[1:] + fh.read(1)
                    if len(marker) < 2:
                        return None
                code = marker[1]
                if code in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    fh.read(3)  # length (2) + precision (1)
                    h, w = struct.unpack(">HH", fh.read(4))
                    return w, h
                if code in (0xD8, 0xD9) or 0xD0 <= code <= 0xD7:
                    continue
                seg_len_bytes = fh.read(2)
                if len(seg_len_bytes) < 2:
                    return None
                seg_len = struct.unpack(">H", seg_len_bytes)[0]
                fh.seek(seg_len - 2, 1)
    except OSError:
        return None


def scan_store_assets(assets_dir: Path, findings: list[Finding]) -> None:
    if not assets_dir.exists():
        findings.append(Finding("WARN", "cross", "ASSETS_DIR", f"Assets directory does not exist: {assets_dir}"))
        return

    checked = 0
    for p in assets_dir.rglob("*"):
        if not p.is_file():
            continue
        ext = p.suffix.lower()
        if ext not in {".png", ".jpg", ".jpeg"}:
            continue
        checked += 1
        rel = str(p.relative_to(assets_dir))
        name_low = p.name.lower()
        size_mb = p.stat().st_size / (1024 * 1024)

        has_alpha = False
        dims = None
        if ext == ".png":
            info = inspect_png(p)
            if info:
                w, h, has_alpha = info
                dims = (w, h)
        else:
            dims = inspect_jpeg(p)

        if not dims:
            continue
        w, h = dims

        if "feature" in name_low and (w, h) == (1024, 500):
            if has_alpha:
                findings.append(Finding("FAIL", "android", "PLAY_FEATURE_ALPHA", f"Google Play Feature Graphic ({w}x{h}) has an alpha channel; must be 24-bit PNG or JPEG without transparency.", rel))
            else:
                findings.append(Finding("PASS", "android", "PLAY_FEATURE_GRAPHIC", f"Valid Google Play Feature Graphic ({w}x{h}, no alpha).", rel))
        elif "icon" in name_low and (w, h) == (1024, 1024):
            if has_alpha:
                findings.append(Finding("FAIL", "ios", "IOS_ICON_ALPHA", f"Apple 1024x1024 App Icon has an alpha channel (triggers ITMS-90717). Flatten onto opaque background.", rel))
            else:
                findings.append(Finding("PASS", "ios", "IOS_ICON", f"Valid Apple App Icon ({w}x{h}, opaque).", rel))
        elif "icon" in name_low and (w, h) == (512, 512):
            if size_mb > 1.0:
                findings.append(Finding("FAIL", "android", "PLAY_ICON_SIZE", f"Google Play 512x512 icon is {size_mb:.2f} MB (max 1 MB).", rel))
            else:
                findings.append(Finding("PASS", "android", "PLAY_ICON", f"Valid Google Play App Icon ({w}x{h}, {size_mb:.2f} MB).", rel))
        elif has_alpha and any(k in name_low for k in ("screen", "shot", "iphone", "ipad", "phone", "tablet")):
            findings.append(Finding("WARN", "cross", "SCREENSHOT_ALPHA", f"Screenshot ({w}x{h}) has an alpha channel; both Apple & Google require opaque screenshots (no transparency).", rel))

    if checked == 0:
        findings.append(Finding("INFO", "cross", "ASSETS_EMPTY", f"No PNG/JPEG images found in {assets_dir}."))


def main() -> int:
    parser = argparse.ArgumentParser(description="Static pre-flight compliance scanner for Google Play & Apple App Store (2026).")
    parser.add_argument("path", nargs="?", default=".", help="Path to mobile app or game project root.")
    parser.add_argument("--countries", default="", help="Comma-separated ISO codes (e.g. US,EU,TR,JP,CN,VN) or 'global' for country compliance advisories.")
    parser.add_argument("--assets", default="", help="Optional path to store assets folder (icons, feature graphic, screenshots) to validate dimensions & alpha channel.")
    parser.add_argument("--json", action="store_true", help="Output findings as JSON.")
    args = parser.parse_args()

    root = Path(args.path).resolve()
    if not root.exists():
        print(f"Error: path does not exist: {root}", file=sys.stderr)
        return 2

    files = list(iter_files(root))
    findings: list[Finding] = []

    has_android = scan_android(root, files, findings)
    has_ios = scan_ios(root, files, findings)
    has_unity = scan_unity(root, findings)
    cross_stacks = detect_cross_platform(root, findings)
    requested_countries = [c.strip().upper() for c in args.countries.split(",") if c.strip()]
    scan_regional_and_policy_signals(root, files, findings, requested_countries)
    if args.assets:
        scan_store_assets(Path(args.assets).resolve(), findings)

    if not (has_android or has_ios or has_unity or cross_stacks):
        findings.append(Finding("INFO", "cross", "STACK_DETECT", "No native Android, iOS, Unity, Flutter, or React Native project markers found. Use manual checklist in references/audit-checklist.md."))

    if args.json:
        print(json.dumps({"root": str(root), "findings": [asdict(f) for f in findings]}, indent=2))
    else:
        print(f"Mobile Store Compliance Audit — {root}")
        print(f"Detected: android={has_android}, ios={has_ios}, unity={has_unity}\n")
        for f in findings:
            loc = f" [{f.file}]" if f.file else ""
            print(f"[{f.level:4}] ({f.platform:7}) {f.rule}: {f.message}{loc}")

    return 1 if any(f.level == "FAIL" for f in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
