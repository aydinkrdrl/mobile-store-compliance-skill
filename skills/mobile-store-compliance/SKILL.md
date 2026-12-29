---
name: mobile-store-compliance
description: >-
  Audits mobile apps and games (native Android/iOS, Unity, Flutter, React Native/Expo)
  against up-to-date Google Play Store and Apple App Store publishing rules, technical
  requirements, privacy/monetization policies, and game-specific guidelines. Use when
  preparing a release, checking store readiness, diagnosing rejections, or building a
  step-by-step Google Play or App Store launch checklist.
---

# Mobile Store Compliance Auditor (Google Play & Apple App Store — 2026)

Use this skill to inspect a mobile app or game project before submission, flag policy or technical rejection risks, and guide the developer through a step-by-step launch.

> **Verification note:** Store deadlines and policies change frequently. The reference files in `references/` capture verified rules as of **late 2026**. Before final submission of a regulated, monetized, or edge-case app, remind the developer to double-check live console notices in Play Console and App Store Connect.

## When to Read Each Reference

- **Google Play rules, API levels, billing, closed testing, assets, step-by-step:** read `references/google-play-2026.md`
- **Apple App Store guidelines (5 pillars), Xcode/SDK, Privacy Manifest, DMA/US rules, age ratings, assets, step-by-step:** read `references/apple-app-store-2026.md`
- **Games, Ads/UMP consent, AI/UGC, IP/4.3 spam, large assets, edge-to-edge, Vitals & regional/tax edge cases:** read `references/games-and-global-edge-cases-2026.md`
- **Country-specific laws & storefront exclusions (China ICP/ISBN, Vietnam Decree 147, US state age laws, Japan MSCA/Kompu Gacha, South Korea GRAC, Australia M/R18+, BE/NL loot boxes, UK OSA, EU DSA/DMA, India, Brazil, Turkey KVKK, GCC):** read `references/country-compliance-2026.md`
- **Rejection appeal templates, Reviewer Notes & Account Deletion page template:** read `references/rejection-appeals-playbook.md`
- **Cross-platform audit checklist (Android, iOS, Unity, Flutter, React Native, Monetization, Games):** read `references/audit-checklist.md`

## Standard Audit Workflow

1. **Scope intake & target countries (ask if unspecified)**
   - Inspect root files to identify stack: Native Android (`build.gradle*`, `AndroidManifest.xml`), Native iOS (`*.xcodeproj`, `Info.plist`, `PrivacyInfo.xcprivacy`), Unity (`ProjectSettings/ProjectVersion.txt`), Flutter (`pubspec.yaml`), React Native / Expo (`package.json`, `app.json` / `app.config.*`).
   - If the user has not stated their **target countries/regions** or **app profile**, ask concisely before finalizing the report:
     1. **Target countries/regions** (e.g., Global, TR, EU/EEA, UK, US, JP, KR, AU, CN, VN, BR, IN, GCC).
     2. **Profile:** App or Game? User accounts? Monetization (Ads / IAP / Subscriptions / Loot boxes)? UGC or AI features? Targets children / mixed audience?
   - **Country-scoped severity rule:** Tailor findings to the user's chosen countries:
     - If a user explicitly targets a restricted market (e.g., **CN** without ICP/ISBN, **VN** for a game without Decree 147 license, **BE/NL** with active paid loot boxes, **EU** with ads but no UMP/DSA), promote that gap to **BLOCKER** for that country.
     - Do not spam irrelevant country warnings for regions the user explicitly excluded.

2. **Run the automated static pre-flight scanner (recommended)**
   ```bash
   python3 scripts/audit_mobile_project.py <path-to-project> --countries <ISO_LIST_OR_GLOBAL> [--assets <path-to-store-assets>]
   ```
   Use `--json` for structured output. Pass `--assets` if the repo has icons/feature graphics/screenshots to verify dimensions and alpha-channel rules (`ITMS-90717`, Play Feature Graphic no-alpha). Treat script hits as signals to verify in full context (especially merged manifests, Unity post-process scripts, and third-party SDKs).

3. **Run manual code & config checks**
   Cross-check the project against `references/audit-checklist.md`:
   - **Build & Toolchain:** Android API 36 (mobile), AAB, 64-bit (`arm64-v8a`), 16 KB page size readiness (hard stop Feb 1, 2027); Xcode 26+ / iOS 26 SDK, `arm64`, `ENABLE_BITCODE = NO`.
   - **Privacy & Legal:** Privacy Policy URL, Data Safety / Nutrition Labels matching actual SDKs, **in-app + web Account Deletion** (Google) and **in-app Account Deletion** (Apple 5.1.1(v)), `PrivacyInfo.xcprivacy` & Required Reason APIs, `ITSAppUsesNonExemptEncryption`, ATT (`NSUserTrackingUsageDescription`), specific `NS*UsageDescription` strings.
   - **Permissions:** Flag `READ_MEDIA_IMAGES`/`READ_MEDIA_VIDEO` (use Android Photo Picker), `ACCESS_BACKGROUND_LOCATION`, `READ_SMS`/`READ_CALL_LOG`, `SCHEDULE_EXACT_ALARM`, missing `android:foregroundServiceType`, and `AD_ID` in child-directed apps.
   - **Auth & Functionality:** Sign in with Apple (Guideline 4.8) if any third-party social login exists; no thin webview wrappers (Guideline 4.2); no placeholder content, broken links, or competing-platform mentions in iOS metadata/UI (Guideline 2.3.10).
   - **Monetization & Games:** Play Billing Library v8+ recommended (v7 deadline Aug 31, 2026), `acknowledgePurchase()` within 3 days, Apple **Restore Purchases** button, subscription disclosures + ToS/Privacy links, **loot box / gacha exact odds disclosure prior to purchase**, IARC & Apple 5-tier age ratings (4+/9+/13+/16+/18+, Jan 12, 2027 descriptors), Kids Category parental gate & no third-party tracking, ad placement/closeability (15s general / 5s kids; no launch interstitials), Guest Play (Apple 5.1.1(v)), Google UMP / TCF v2.2 + `app-ads.txt`, AI/UGC report+block, PAD/ODR large assets, edge-to-edge safe areas.
   - **Country & Regional Distribution (`references/country-compliance-2026.md`):** Explicitly evaluate every target country/region before recommending global launch:
     - **China (Mainland):** MIIT ICP Filing (ALL apps on iOS China) + NPPA ISBN license (games) + CAC AI / Security Assessment → recommend geo-exclude unless licensed local Chinese partner exists.
     - **Vietnam:** Decree 147/2024/ND-CP ABEI/MIC game license + local publisher → recommend geo-exclude for games unless licensed local partner exists.
     - **Belgium & Netherlands:** Paid randomized loot boxes treated as illegal gambling → geo-disable loot boxes or exclude BE/NL.
     - **Australia:** Paid loot boxes force **M (15+)** minimum; simulated gambling forces **R18+**.
     - **United States:** COPPA (<13), CCPA/CPRA, and state age-verification laws (TX SB 2420, UT, LA, CA, AL) → honor **Google Play Age Signals API** & Apple age-range signals.
     - **EU / EEA:** GDPR, **EU DSA Trader Status**, EU DMA, and Google-certified CMP (UMP / TCF v2.2) + in-game "Privacy Options" button.
     - **United Kingdom:** UK Online Safety Act (Ofcom) effective age assurance for 18+/UGC + UK GDPR + UMP.
     - **Japan:** MSCA (late 2025 alt stores/billing), **Kompu Gacha ban**, Funds Settlement Act (>¥10M unused paid currency).
     - **South Korea:** GRAC age ratings (GRAC-19 adult gate), statutory loot box odds disclosure, Telecom Business Act alt billing.
     - **India / Brazil / Saudi Arabia & GCC:** India (DPDP Act, RBI recurring e-mandate, state RMG bans); Brazil (LGPD, ClassInd); Saudi/GCC (GAMR, cultural/gambling content rules).
     - **Turkey & International Tax / Sanctions:** Turkey KVKK (Aydınlatma Metni & Açık Rıza); **W-8BEN / W-8BEN-E** tax treaty form for non-US devs (avoids 30% withholding); Russia/Belarus monetization & billing suspension.

4. **Produce a prioritized compliance report**
   Group findings into:
   - **BLOCKER (Will Reject):** Guaranteed automated or manual rejection items with exact file paths, rule citations, and fixes.
   - **HIGH RISK (Policy / Review Friction):** Items likely to trigger questions, delays, or follow-up rejections (missing demo account, vague purpose strings, edge-to-edge ad close buttons, 12-tester/14-day closed testing gate).
   - **PASS:** Key requirements explicitly verified as compliant.
   - **MANUAL CHECK (Console / Legal):** Items that cannot be proven from code alone (D-U-N-S, EU DSA Trader Status, IARC/Age Rating answers, Data Safety/Privacy Labels, screenshots, store listing copy, demo credentials).
   - **COUNTRY DISTRIBUTION ADVISORY:** A compact table of countries that are **Safe to Launch**, **Require Local Action** (e.g., EU UMP/DSA, US Age Signals, AU M/R18+, KR GRAC, TR KVKK/W-8BEN), or **Recommend Exclude** (e.g., China without ICP/ISBN, Vietnam games without Decree 147 license, BE/NL if paid loot boxes are active).

5. **Provide concrete next steps**
   Give the smallest actionable fix per BLOCKER/HIGH RISK item, plus the exact store-console steps from the relevant reference file when the user asks how to publish.

## Guardrails

- Never claim legal compliance as a substitute for qualified legal advice (especially for gambling/RMG, health/medical, financial services, children's privacy laws, or regional DMA/court rules).
- Do not fabricate store deadlines, fee rates, or SDK requirements; cite the exact values from `references/` or verify live official docs when asked about a date past late 2026.
- Do not inspect or print secrets/keystores/API keys found in the project while auditing.
