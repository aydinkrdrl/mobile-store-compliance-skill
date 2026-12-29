# Mobile Store Pre-Submission Audit Checklist (2026)

Use `PASS`, `FAIL`, `WARN`, or `N/A` for each item when auditing a codebase.

## A. Android / Google Play Code Checks
- [ ] `compileSdk >= 36` and `targetSdk >= 36` (phones/tablets effective Aug 31, 2026)
- [ ] Build output is Android App Bundle (`.aab`), enrolled in Play App Signing
- [ ] `arm64-v8a` included for all native `.so` libraries (64-bit requirement)
- [ ] **16 KB page size** readiness checked (AGP `>= 8.5.1`, NDK `>= r28`, ELF alignment verified; hard stop Feb 1, 2027)
- [ ] `com.android.billingclient:billing` is **v8+** (v7 deadline Aug 31, 2026)
- [ ] `READ_MEDIA_IMAGES` / `READ_MEDIA_VIDEO` NOT requested for one-off picking (use Android Photo Picker)
- [ ] No unjustified `ACCESS_BACKGROUND_LOCATION`, `READ_SMS`, `SEND_SMS`, `READ_CALL_LOG`, `SCHEDULE_EXACT_ALARM`, `USE_EXACT_ALARM`
- [ ] Every foreground `<service>` declares an accurate `android:foregroundServiceType`
- [ ] `android:exported` explicitly set on components with `<intent-filter>`
- [ ] **Children-only apps:** `com.google.android.gms.permission.AD_ID` removed from merged manifest (`tools:node="remove"`)

## B. iOS / Apple App Store Code Checks
- [ ] Built with **Xcode 26+ / iOS 26 SDK** (required since April 28, 2026)
- [ ] Release architecture is `arm64` and `ENABLE_BITCODE = NO`
- [ ] `ITSAppUsesNonExemptEncryption` explicitly set in `Info.plist`
- [ ] `PrivacyInfo.xcprivacy` exists and is included in **Copy Bundle Resources**
- [ ] Required Reason APIs declared (`UserDefaults`, `FileTimestamp`, `SystemBootTime`, `DiskSpace`, `ActiveKeyboards`)
- [ ] Third-party SDKs updated to versions bundling signed `PrivacyInfo.xcprivacy`
- [ ] Every `NS*UsageDescription` string is specific and user-facing (not generic)
- [ ] `NSUserTrackingUsageDescription` present if using IDFA / cross-app tracking (ATT prompt before tracking)
- [ ] No deprecated `UIWebView` references and no private API / dynamic code execution (`eval`, remote code download)
- [ ] App icon is `1024×1024` PNG, opaque (no alpha channel), no pre-baked rounded corners
- [ ] `.entitlements` contains only actually used capabilities matching Apple Developer Portal App ID
- [ ] No competing-platform text/icons (`Android`, `Google Play`) in iOS UI, screenshots, or metadata

## C. Cross-Platform Engine Specifics (if applicable)
- **Unity:** Scripting Backend = `IL2CPP`, Target Architecture = `ARM64`, Android Target API = `36`, Build App Bundle (`.aab`) enabled, iOS usage descriptions filled, privacy manifests bundled, stale Gradle/Manifest templates checked.
- **Flutter / React Native / Expo:** Inspect generated/native `android/` and `ios/` folders (and `app.json` / `app.config.*` plugins) so managed plugins do not silently inject `READ_MEDIA_*`, `AD_ID`, or outdated Billing/SDK versions.

## D. Auth, Privacy, Monetization & Games (Both Stores)
- [ ] **Sign in with Apple (Apple 4.8):** Offered as an equivalent option if any third-party social login exists
- [ ] **Account Deletion:** Both **in-app** deletion AND **public web deletion URL** (Google Play); **in-app** full deletion (Apple 5.1.1(v))
- [ ] **Demo / Reviewer Account:** Working test credentials ready for Play Console *App access* & App Store Connect *Review Notes*
- [ ] **Purchases & Subscriptions:** `acknowledgePurchase()` within 3 days (Google); **Restore Purchases** button + clear renewal/cancel terms + EULA/Privacy links (Apple)
- [ ] **Loot Boxes / Gacha:** Exact drop rates/probabilities disclosed **prior to purchase** directly in the purchase UI
- [ ] **Ads:** No unexpected launch/mid-action interstitials; close button visible within **15s** (**5s** kids) and clear of edge-to-edge system bars; Kids Category uses **no** third-party analytics/behavioral ads + includes **Parental Gate**
- [ ] **EEA/UK Ad Consent (UMP / TCF v2.2):** Google-certified CMP integrated + in-game "Privacy Options" button + valid `app-ads.txt` on developer domain
- [ ] **Guest Play (Apple 5.1.1(v)):** Login is NOT forced if core gameplay/features work without an account
- [ ] **AI Content & UGC:** In-app report/flag + user block + moderation for chat/usernames/AI outputs; explicit consent before sending user data to third-party AI APIs
- [ ] **IP / Reskin / Spam (Apple 4.3 & 5.2):** Commercial licenses for fonts/audio/assets; no trademarked names/logos; not a thin asset-store reskin
- [ ] **Network, Safe Area & Stability:** HTTPS only (no cleartext HTTP / `NSAllowsArbitraryLoads`); clean offline/retry screen (no infinite spinner); Android 15/16 edge-to-edge & iOS notch/iPad safe areas tested; PAD/ODR used if assets exceed base size limit
- [ ] **Minimum Functionality & Polish:** No thin webview wrapper (Apple 4.2), no crashes, no placeholder text ("Lorem ipsum", "TODO"), no broken links

## E. Console & Store Listing Manual Checks
- [ ] **Android Vitals Targets:** User-perceived crash rate `< 1.09%`, ANR rate `< 0.47%`
- [ ] **Google Play:** Personal account created after Nov 13, 2023 → **12 testers / 14 consecutive days Closed Testing** completed
- [ ] **Google Play:** Data Safety form, IARC content rating, Target audience, Privacy Policy URL, Feature Graphic (`1024×500`, no alpha), Icon (`512×512`), 2–8 phone screenshots
- [ ] **Apple App Store:** **Small Business Program** (if ≤ $1M/yr), **Age Rating Questionnaire** (4+/9+/13+/16+/18+; Jan 12, 2027 descriptors), Nutrition Labels, Support URL, Privacy Policy URL, iPhone 6.3" & iPad 13" (if supported) screenshots

## F. Country & Regional Compliance Checklist (`references/country-compliance-2026.md`)
- [ ] **China (Mainland):** Excluded from App Store China UNLESS holding a valid **MIIT ICP Filing Number** (all apps), **NPPA ISBN License** (games), Security Assessment (chat/UGC/encryption), and CAC AI filing (if using generative AI)
- [ ] **Vietnam:** Excluded for games UNLESS partnered with a licensed local Vietnamese publisher holding an **ABEI / MIC game license** (Decree 147/2024/ND-CP)
- [ ] **Belgium & Netherlands:** Paid randomized loot boxes disabled via geo-flag OR countries excluded
- [ ] **Australia:** Paid loot boxes rated minimum **M (15+)**; simulated gambling rated **R18+** via IARC/Apple questionnaire
- [ ] **United States:** COPPA (<13) compliance; CCPA/CPRA privacy/opt-out notice; **Google Play Age Signals API** & Apple age-range signals honored for state laws (TX SB 2420, UT, LA, CA, AL)
- [ ] **European Union (EEA):** **EU DSA Trader Status** declared & verified; GDPR privacy notice; **Google UMP (TCF v2.2)** + in-game "Privacy Options" button if serving ads; EU DMA terms checked if using alternative billing
- [ ] **United Kingdom:** **UK Online Safety Act** effective age assurance (no weak birthdate-only gate for 18+/UGC) + UK GDPR + UMP
- [ ] **Japan:** **No Kompu Gacha** ("complete set" gacha) mechanics; MSCA alternative billing/store rules reviewed if applicable; Funds Settlement Act monitored if unused paid virtual currency approaches ¥10M
- [ ] **South Korea:** **GRAC** maturity rating properly mapped (GRAC-19 adult gate if applicable); statutory exact **loot box drop rates** disclosed in-game & store
- [ ] **India:** **DPDP Act** privacy notice; native Play/Apple billing used for INR subscriptions (RBI recurring e-mandate); state-level RMG/fantasy bans respected
- [ ] **Brazil:** **LGPD** privacy compliance & **ClassInd** age rating mapped
- [ ] **Saudi Arabia / GCC:** **GAMR** age rating & cultural/gambling/explicit content norms reviewed (or geo-excluded)
- [ ] **Turkey & International Tax / Sanctions:** **KVKK** Aydınlatma Metni & Açık Rıza provided if targeting TR; **W-8BEN / W-8BEN-E** submitted (non-US devs) to avoid 30% US tax withholding; Russia/Belarus monetization & billing suspension accounted for
