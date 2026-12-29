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
- [ ] **Minimum Functionality & Polish:** No thin webview wrapper (Apple 4.2), no crashes, no placeholder text ("Lorem ipsum", "TODO"), no broken links

## E. Console & Store Listing Manual Checks
- [ ] Google Play: Personal account created after Nov 13, 2023 → **12 testers / 14 consecutive days Closed Testing** completed
- [ ] Google Play: Data Safety form, IARC content rating, Target audience, Privacy Policy URL, Feature Graphic (`1024×500`, no alpha), Icon (`512×512`), 2–8 phone screenshots
- [ ] Apple App Store: **EU DSA Trader Status**, **Small Business Program** (if ≤ $1M/yr), **Age Rating Questionnaire** (4+/9+/13+/16+/18+; Jan 12, 2027 descriptors), Nutrition Labels, Support URL, Privacy Policy URL, iPhone 6.3" & iPad 13" (if supported) screenshots
