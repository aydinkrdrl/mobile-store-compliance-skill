# Apple App Store Publishing Guide & Compliance Reference (2025–2026)

> **As of:** December 2026. SDK deadlines, regulatory updates, age-rating milestones, and metadata limits are compiled from official Apple Developer documentation and current legal/policy developments. Always verify live notices in App Store Connect before release.

---

## 1. Developer Account Setup

- **Apple Developer Program Fee:** **$99 USD/year** (Individual and Organization).
- **Account Types:**
  - **Individual:** Enrolled under your legal name; displays personal name as Seller. Government-issued photo ID verification via Apple Developer app. No D-U-N-S required.
  - **Organization:** Enrolled as a legal entity; displays company name as Seller. **Requires a D-U-N-S Number** (9-digit Dun & Bradstreet ID) + public company website.
- **EU Digital Services Act (DSA) Trader Status (Mandatory since Feb 17, 2025):**
  - Developers distributing on the EU App Store **must** declare **Trader** or **Non-Trader** status in App Store Connect.
  - Traders must provide **verified public contact details** (address, phone, email) displayed on the EU product page.
- **App Store Small Business Program (15% Commission):**
  - Reduces standard commission on paid apps, IAPs, and subscriptions from **30% → 15%**.
  - Eligibility: **≤ $1 million USD in annual proceeds** across associated accounts in the prior calendar year.
  - **Not automatic** — Account Holder must enroll and accept Schedule 2 (Paid Applications Agreement).
- **Sources:**
  - [Apple Developer Program](https://developer.apple.com/programs/)
  - [App Store Small Business Program](https://developer.apple.com/app-store/small-business-program/)
  - [DSA Compliance in App Store Connect](https://developer.apple.com/help/app-store-connect/manage-compliance-information/manage-european-union-digital-services-act-trader-requirements/)

---

## 2. Technical Requirements (2026)

- **Minimum Xcode & SDK Requirement (Effective April 28, 2026):**
  - All new apps and updates uploaded to App Store Connect **must be built with Xcode 26 or later** using the **iOS 26 SDK** (and matching iPadOS 26 / tvOS 26 / visionOS 26 / watchOS 26 SDKs).
  - Applies to the **build toolchain/SDK**, not the minimum deployment target.
- **Tooling:** macOS + Xcode 26+, Transporter / `xcrun altool` / App Store Connect API, TestFlight.
- **Architecture & Networking:**
  - **64-bit (`arm64`)** required.
  - **IPv6-only network support** required (no hardcoded IPv4 literals).
  - **Bitcode:** Deprecated; keep `ENABLE_BITCODE = NO`.
- **Privacy Manifest (`PrivacyInfo.xcprivacy`) & Required Reason APIs:**
  - Must be included in **Copy Bundle Resources** and in privacy-impacting third-party SDKs.
  - Declares `NSPrivacyTracking`, `NSPrivacyTrackingDomains`, `NSPrivacyCollectedDataTypes`, and `NSPrivacyAccessedAPITypes` (with Apple-approved reason codes such as `CA92.1`, `C617.1`).
  - **5 Required Reason API categories:**
    1. `NSPrivacyAccessedAPICategoryUserDefaults`
    2. `NSPrivacyAccessedAPICategoryFileTimestamp`
    3. `NSPrivacyAccessedAPICategorySystemBootTime`
    4. `NSPrivacyAccessedAPICategoryDiskSpace`
    5. `NSPrivacyAccessedAPICategoryActiveKeyboards`
  - Missing manifests or invalid codes trigger `ITMS-91053` / `ITMS-91061`.
- **Export Compliance (Encryption):**
  - If using only standard OS/exempt encryption (HTTPS/TLS via `URLSession`, standard `CryptoKit`, etc.), add to `Info.plist`:
    ```xml
    <key>ITSAppUsesNonExemptEncryption</key>
    <false/>
    ```
  - Custom encryption, VPNs, or proprietary E2E encryption require `true` and U.S. export compliance docs.
- **Sources:**
  - [Upcoming App Store Requirements](https://developer.apple.com/news/upcoming-requirements/)
  - [Privacy Manifest Files](https://developer.apple.com/documentation/bundleresources/privacy-manifest-files)
  - [Describing Use of Required Reason API](https://developer.apple.com/documentation/bundleresources/describing-use-of-required-reason-api)

---

## 3. App Store Review Guidelines — All 5 Pillars & Gotchas

Official reference: [App Store Review Guidelines](https://developer.apple.com/app-store/review/guidelines/)

1. **Safety (1.x):** UGC/objectionable content (1.2) requires filtering, reporting, blocking abusive users, and contact info. Kids Category (1.3) has strict child safety rules.
2. **Performance (2.x):**
   - **2.1 (App Completeness):** No crashes, placeholder text ("Lorem ipsum", "TODO", "Coming soon"), broken links, empty screens, or test buttons.
   - **2.3.10 (Other Platforms):** Do not reference competing platforms ("Android", "Google Play", "Xbox", "PlayStation") in UI, screenshots, or metadata unless strictly relevant.
   - **2.5.2 (Software Requirements):** **No private APIs** and **no downloading/executing dynamic code** that alters core behavior outside review.
3. **Business (3.x):**
   - **3.1.1 (In-App Purchase):** Digital goods, unlockables, subscriptions, virtual currencies, and loot boxes must use Apple IAP (subject to regional DMA/court rules below).
4. **Design (4.x):**
   - **4.2 (Minimum Functionality):** Rejects thin webview wrappers, repackaged websites, and template spam without native value.
   - **4.8 (Sign in with Apple):** Mandatory as an **equivalent option** whenever third-party/social login (Google, Facebook, X, etc.) creates or authenticates a primary account.
5. **Legal (5.x):**
   - **5.1.1 (Privacy):** Accurate Privacy Policy link inside app and on App Store Connect; explicit consent before sharing user data with third parties (including third-party AI models/analytics).
   - **5.1.1(v) (In-App Account Deletion):** Any app supporting account creation must let users initiate **full account deletion directly inside the app** (not just deactivation or "email us").
   - **App Tracking Transparency (ATT):** Required before accessing IDFA or tracking across other companies' apps/websites (`NSUserTrackingUsageDescription`).
   - **App Privacy Nutrition Labels:** Must match all data collected by your app **and** third-party SDKs.
   - **Purpose Strings (`Info.plist`):** Specific, user-facing explanations required (`NSCameraUsageDescription`, `NSPhotoLibraryUsageDescription`, `NSMicrophoneUsageDescription`, `NSLocationWhenInUseUsageDescription`, etc.). Generic text causes rejection.

---

## 4. Monetization, IAP & Regional Rules (2025–2026)

- **Core IAP Rules (3.1.1):**
  - Digital goods/unlocks must use Apple IAP.
  - **Restore Purchases button:** Required for non-consumables and auto-renewable subscriptions.
  - **Subscription Disclosures:** Paywall must clearly show title, duration, price, auto-renewal terms, cancellation instructions, and working links to **Terms of Use (EULA)** and **Privacy Policy**.
- **Standard Global Commissions:** **30%** standard; **15%** for auto-renewable subscriptions after Year 1; **15%** via Small Business Program (≤ $1M/year).
- **European Union (DMA — Unified Business Terms):**
  - Replaced legacy per-install CTF model for digital transactions with **Unified Business Terms (UBT)** and **Core Technology Commission (CTC)**.
  - Reported EU commission tiers:
    | Payment / Distribution Route | Standard Rate | Small Business / Subs (>Yr 1) |
    |---|---|---|
    | Apple IAP | 26% | 15% |
    | Alternative In-App Payment Processing | 20% | 10% |
    | Out-of-App Offer w/ Actionable Link | 15% | 10% |
    | Alternative Distribution (Web / Marketplace) | 5% (CTC) | 5% (CTC) |
  - Monthly transaction reporting via External Purchase Server API is required.
- **United States (*Epic v. Apple*, 2025–2026):**
  - District Court contempt ruling (Apr 2025) and Ninth Circuit ruling (Dec 2025) barred punitive scare screens while allowing a "reasonably necessary" fee.
  - Apple proposed scaled-back external-link rates (Aug 2026: 15% standard / 10% renewals / 5% Small Business).
  - U.S. Supreme Court granted cert (June 30, 2026; Docket 25-1311), oral arguments scheduled **January 11, 2027**. Verify current entitlements before using US external links.
- **Sources:**
  - [EU DMA Support](https://developer.apple.com/support/dma-and-apps-in-the-eu/)
  - [External Purchase Docs](https://developer.apple.com/documentation/externalpurchase)

---

## 5. Game-Specific Rules

- **Loot Boxes / Gacha Odds Disclosure (3.1.1):** Exact drop rates/odds must be disclosed **prior to purchase** directly in the purchase flow.
- **Updated Age Rating Tiers (2025–2027):**
  - **5 granular tiers:** **4+, 9+, 13+, 16+, and 18+** (replacing 4+/9+/12+/17+).
  - **Key Deadlines:**
    - **January 31, 2026:** Updated questionnaire mandatory to avoid update interruptions.
    - **September 2026:** Social media capability questions mandatory.
    - **January 12, 2027:** Mandatory compliance for **all** apps to declare **Shared Location** and **Dating and Relationships** descriptors.
- **Kids Category (1.3 & 5.1.4):**
  - **Parental Gate** required before external links, purchases, or permission/data prompts.
  - **No third-party analytics or behavioral advertising.**
  - Ads must be contextual, age-appropriate, and human-reviewed.
- **Game Center & Controller Support:** If supporting physical controllers (`GameController`), ensure full menu/gameplay navigation without touch-only dead ends.
- **Sources:**
  - [Age Ratings Update](https://developer.apple.com/news/?id=7332234z)
  - [Kids Category Requirements](https://developer.apple.com/app-store/kids-apps/)

---

## 6. Store Listing & Metadata Specifications

- **App Icon:** **1024 × 1024 px** square PNG, **no alpha channel / transparency** (`ITMS-90717`), **no pre-applied rounded corners**. Icon Composer (Xcode 26) recommended for layered Dark/Tinted/Liquid Glass icons.
- **Screenshots (1–10 per device size / localization, PNG/JPEG, no alpha):**
  - **iPhone 6.3" (primary required):** `1206 × 2622 px` or `1179 × 2556 px`
  - **iPhone 6.9" (optional):** `1320 × 2868 px`, `1290 × 2796 px`, or `1260 × 2736 px`
  - **iPad 13" (required if iPadOS supported):** `2064 × 2752 px` or `2048 × 2732 px`
- **App Preview Videos:** Up to **3** per size/locale, **15–30 seconds**, max **500 MB**, H.264 (`.mov`/`.m4v`/`.mp4`) or ProRes 422 HQ (`.mov`).
- **Text Limits:**
  - **App Name:** max **30 chars** (min 2)
  - **Subtitle:** max **30 chars**
  - **Keywords:** max **100 bytes** (comma-separated, no spaces after commas)
- **Required URLs & Review Info:** Live **Support URL**, live **Privacy Policy URL**, and **App Review Notes + working Demo Account** (no blocking 2FA) for login-gated apps/games.
- **Sources:**
  - [Screenshot Specifications](https://developer.apple.com/help/app-store-connect/reference/screenshot-specifications/)
  - [App Preview Specifications](https://developer.apple.com/help/app-store-connect/reference/app-preview-specifications/)

---

## 7. Step-by-Step Publishing Process

1. **Identifiers, Certificates & Provisioning Profiles:** Register Bundle ID with required capabilities (IAP, Push, Sign in with Apple, Game Center, etc.). Configure Xcode Automatic Signing or manual Distribution Certificate + Provisioning Profile.
2. **Archive & Upload:** Increment `CFBundleShortVersionString` & `CFBundleVersion`. In Xcode 26+: **Any iOS Device (arm64)** → **Product > Archive** → **Distribute App > App Store Connect** (or Transporter / `xcrun altool`). Fix any `ITMS-*` errors.
3. **App Store Connect Setup:** Create app record, bundle ID, language, SKU, pricing/availability. Complete **App Privacy Nutrition Labels**, **Age Rating Questionnaire**, **EU DSA Trader Status**, and **Paid Applications Agreement** (Schedule 2) + tax/banking if monetizing. Upload metadata, screenshots, URLs, Review Notes/demo credentials, and attach IAPs/subscriptions.
4. **TestFlight Beta Testing:** Clear export compliance. **Internal:** up to 100 (no review). **External:** up to 10,000 (first build per version needs Beta App Review). Builds expire after **90 days**.
5. **App Review Submission:** Choose build, release mode (Manual, Automatic, or **7-Day Phased Release** for updates), and submit.
6. **Phased Release (Updates Only):** Day 1: 1% → Day 2: 2% → Day 3: 5% → Day 4: 10% → Day 5: 20% → Day 6: 50% → Day 7: 100%. Can pause up to 30 days total.
7. **Expedited Review & Resolution Center:** Expedited Review only for critical fixes/time-sensitive events. On rejection, respond in **Resolution Center** with concrete fixes or demo videos.
