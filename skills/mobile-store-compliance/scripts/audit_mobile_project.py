#!/usr/bin/env python3
"""Zero-dependency static pre-flight scanner for Google Play & Apple App Store compliance."""

from __future__ import annotations

import argparse
import json
import re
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

TEXT_EXTS = {".gradle", ".kts", ".xml", ".plist", ".pbxproj", ".entitlements", ".json", ".yaml", ".yml", ".swift", ".m", ".mm", ".kt", ".java", ".cs"}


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


def main() -> int:
    parser = argparse.ArgumentParser(description="Static pre-flight compliance scanner for Google Play & Apple App Store (2026).")
    parser.add_argument("path", nargs="?", default=".", help="Path to mobile app or game project root.")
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
