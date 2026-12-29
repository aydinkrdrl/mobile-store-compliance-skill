# Mobile Store Compliance Skill (Google Play & Apple App Store — 2026)

Reusable AI agent **Skill** (`SKILL.md` + verified 2026 references + zero-dependency Python pre-flight scanner) to audit mobile apps and games before submitting them to **Google Play Store** and **Apple App Store**.

Works with **Antigravity**, **Claude Code**, **Codex**, **Cursor**, and any agent that reads `SKILL.md` instructions.

---

## What's Included

```text
skills/mobile-store-compliance/
├── SKILL.md                                   # Interactive country-scoped audit workflow & decision rubric
├── references/
│   ├── google-play-2026.md                    # Verified Google Play rules, API 36, 16 KB, billing, 12/14 closed test, step-by-step
│   ├── apple-app-store-2026.md                # Verified Apple guidelines (5 pillars), Xcode 26/iOS 26, Privacy Manifest, DMA/US, age ratings, step-by-step
│   ├── games-and-global-edge-cases-2026.md    # Ads/UMP (TCF v2.2), app-ads.txt, Guest Play, AI/UGC, IP/4.3 spam, PAD/ODR, edge-to-edge, Vitals, tax/China
│   ├── country-compliance-2026.md             # Country-by-country matrix (China, Vietnam, US states, EU, UK, Japan, Korea, Australia, BE/NL, India, Brazil, Turkey, GCC)
│   ├── rejection-appeals-playbook.md          # Fast fix/appeal table + copy-paste Review Notes & Account Deletion page templates
│   └── audit-checklist.md                     # Pass/Fail/Warn checklist (Android, iOS, Unity, Flutter, RN/Expo, Games, Monetization, Countries)
└── scripts/
    └── audit_mobile_project.py                # Zero-dependency static + PNG/JPEG asset scanner (--countries, --assets, --json)
examples/
└── store-compliance-ci.yml                    # Drop-in GitHub Actions CI workflow
```

---

## Installation

### Option 1: Clone directly into your agent skills folder

**Antigravity (global):**
```bash
git clone https://github.com/aydinkrdrl/mobile-store-compliance-skill.git
cp -r mobile-store-compliance-skill/skills/mobile-store-compliance ~/.gemini/config/skills/
```

**Claude Code (global):**
```bash
git clone https://github.com/aydinkrdrl/mobile-store-compliance-skill.git
cp -r mobile-store-compliance-skill/skills/mobile-store-compliance ~/.claude/skills/
```

**Project-local (`.agents/skills/`):**
```bash
mkdir -p .agents/skills
cp -r mobile-store-compliance-skill/skills/mobile-store-compliance .agents/skills/
```

**Windows (PowerShell):**
```powershell
git clone https://github.com/aydinkrdrl/mobile-store-compliance-skill.git
Copy-Item -Recurse mobile-store-compliance-skill\skills\mobile-store-compliance "$HOME\.gemini\config\skills\"
```

### Option 2: Run the static pre-flight scanner directly (no agent needed)

```bash
python3 skills/mobile-store-compliance/scripts/audit_mobile_project.py /path/to/your/app-or-game --countries TR,EU,US
```

Validate store icons, feature graphic, and screenshots (dimensions + alpha-channel check) and output JSON for CI/CD:
```bash
python3 skills/mobile-store-compliance/scripts/audit_mobile_project.py /path/to/your/app-or-game --countries global --assets /path/to/store-assets --json
```

Drop-in GitHub Actions workflow: see `examples/store-compliance-ci.yml`.

---

## What It Audits

- **Google Play (2026):** Target API 36 (phones/tablets), `.aab`, `arm64-v8a`, **16 KB page size** (hard stop Feb 1, 2027), Billing Library v8+ (v7 deadline Aug 31, 2026), **12 testers / 14 days** closed testing for new personal accounts, **in-app + web Account Deletion**, Photo Picker vs `READ_MEDIA_IMAGES`/`VIDEO`, `foregroundServiceType`, `AD_ID` removal for kids, IARC & loot box odds, Better Ads (15s / 5s closeability, no launch interstitials).
- **Apple App Store (2026):** **Xcode 26+ / iOS 26 SDK** (Apr 28, 2026), `PrivacyInfo.xcprivacy` & Required Reason APIs, `ITSAppUsesNonExemptEncryption`, ATT & specific `NS*UsageDescription` strings, **Sign in with Apple (4.8)**, **in-app Account Deletion (5.1.1(v))**, Guideline 4.2 & 2.3.10, **Restore Purchases** & subscription disclosures, EU DMA Unified Business Terms, US *Epic v. Apple* notes, **5-tier age ratings** (`4+/9+/13+/16+/18+`, Jan 12, 2027 descriptors), Kids Category parental gate, loot box odds disclosure.

---

## Türkçe Kısa Kullanım

Bu skill'i kurduktan sonra ajanına şunu yazman yeterli:
> "Bu projeyi Google Play ve Apple App Store kurallarına göre denetle."

Ajan `SKILL.md` akışını çalıştırıp `audit_mobile_project.py` taramasını ve `references/` altındaki 2026 kontrol listelerini uygulayarak `BLOCKER / HIGH RISK / PASS / MANUAL CHECK` raporu üretir.

---

## Disclaimer

This repository is an engineering compliance checklist and static helper, **not legal advice**. Store policies, deadlines, and regional rules (EU DMA, US litigation, gambling/health/finance regulations) change frequently—always verify live notices in Google Play Console and App Store Connect before releasing.

## License

MIT
