# Google Play Store Publishing Guide & Compliance Reference (2025–2026)

> **As of:** December 2026. Deadlines, API levels, fees, and policy thresholds are compiled from official Google Play and Android Developers documentation. Always verify live console notices before release.

---

## 1. Developer Account Setup

| Requirement | Personal Account | Organization Account |
| :--- | :--- | :--- |
| **Registration Fee** | **$25 USD** one-time (via Google Payments profile) | **$25 USD** one-time (via Google Payments profile) |
| **Public Store Display** | Legal personal name (and address if monetized/paid) | Registered legal business/company name |
| **D-U-N-S Number** | Not required | **Mandatory** (9-digit Dun & Bradstreet ID; free processing can take up to ~30 days) |
| **Identity Verification** | Government-issued ID + verified email/phone | D-U-N-S + business registration/tax docs + official website (verified via Google Search Console) + public org phone/email |
| **Mandatory Closed Testing Gate** | **Required** for personal accounts created **after November 13, 2023**: **12 testers opted in continuously for 14 consecutive days** | **Exempt** (can publish directly to Production once checks pass) |
| **Mandatory Account Type Rules** | General/indie/hobbyist apps | **Mandatory** for financial services, health/medical apps, VPN services, and government apps |

### Closed Testing Requirement Details (New Personal Accounts)
- **Threshold:** Minimum **12 testers** (previously 20; lowered to 12).
- **Duration:** **14 consecutive days** continuously opted in and installed.
- **Track:** Must be a **Closed Testing** track. **Internal Testing does not count.**
- **Common Reset/Rejection Pitfalls:**
  - Dropping below 12 active opted-in testers breaks the continuous streak (recruit 15–20 as a buffer).
  - Testers never opening the app ("insufficient engagement") can cause Google to reject the Production access questionnaire and require another 14-day cycle.
  - After 14 days, submit the **Production access questionnaire** in Play Console describing testing methods and feedback collected.
- **Sources:**
  - [Google Play Console Help — Testing requirements](https://support.google.com/googleplay/android-developer/answer/14151465)
  - [Android Developers — Launch checklist](https://developer.android.com/google/play/publishing)

---

## 2. Technical Requirements (2025–2026)

### Target API Level (Effective August 31, 2026)
| Form Factor | New Apps & Updates | Existing Apps (Visibility Floor) |
| :--- | :--- | :--- |
| **Phones & Tablets** | **Android 16 (API level 36)** or higher | **Android 15 (API level 35)** or higher (lower targets hidden from new users on newer OS versions) |
| **Wear OS & Android Automotive OS** | **Android 15 (API level 35)** or higher | Restricted visibility below API 33 (Wear OS) / API 31 (Automotive) |
| **Android TV & Android XR** | **Android 14 (API level 34)** or higher | Restricted visibility on newer OS versions |

- Extensions in Play Console can extend the August 31 deadline up to **November 1** of the same year.
- **Source:** [Target API level requirements](https://support.google.com/googleplay/android-developer/answer/11926878)

### Build Format, Architecture & Signing
- **Android App Bundle (`.aab`):** Mandatory upload format replacing monolithic APKs.
- **64-Bit Support:** Mandatory for any app including native code (C/C++ `.so` libraries). Must ship `arm64-v8a`.
- **16 KB Memory Page Size Requirement:**
  - Original target: **November 1, 2025** for apps targeting Android 15+ on 64-bit devices (extensions into May 2026).
  - **Hard Enforcement Deadline:** **February 1, 2027** — updates without 16 KB page size support for native `.so` binaries will be rejected.
  - Pure Java/Kotlin apps with no native `.so` libraries (including in third-party SDKs) are already compliant.
  - Recommended toolchain: **AGP 8.5.1+** and **NDK r28+**. Verify with Android Studio **APK Analyzer** or `readelf -l`.
- **Play App Signing:** Mandatory for all `.aab` uploads. Two-key model:
  - **Upload key:** Held by developer locally (`.jks`) to sign uploads (resettable by Google if lost).
  - **App signing key:** Held securely by Google to sign APKs delivered to users.
- **Sources:**
  - [Support 16 KB page sizes](https://developer.android.com/guide/practices/page-sizes)
  - [Use Play App Signing](https://support.google.com/googleplay/android-developer/answer/9842756)

---

## 3. Policies & Compliance

### Privacy Policy & Data Safety Section
- **Privacy Policy:** Valid, publicly accessible URL listed both in Play Console and inside the app. Must accurately disclose data collection, sharing, retention, and deletion.
- **Data Safety Form:** Mandatory declaration under **App content** covering every data type collected or shared by **your code AND all embedded third-party SDKs** (analytics, ads, crash reporting, payments). Mismatches trigger rejection or removal.

### Account Deletion Policy (In-App + Web Link)
Applies to **any app that allows account creation**:
1. **In-App Deletion Path:** Clear, easy-to-find option inside the app (e.g., *Account Settings* / *Profile*).
2. **External Web Link:** Public web URL submitted in Play Console where users can request deletion **without reinstalling the app**.
   - Must load cleanly, explicitly name the app or developer, and offer a real request path (generic privacy policy links or dead email addresses get rejected).
- **Full Deletion vs Deactivation:** Deactivating/freezing does **not** comply. Data retained for legal/tax/fraud/security reasons must be explicitly disclosed.
- **Source:** [Understanding Google Play's app account deletion requirements](https://support.google.com/googleplay/android-developer/answer/13327111)

### Restricted & Sensitive Permissions
- **Photo & Video Permissions (`READ_MEDIA_IMAGES` / `READ_MEDIA_VIDEO`):**
  - Full enforcement began **May 28, 2025**.
  - Prohibited for occasional/one-off access (profile photo, receipt upload, chat attachment). **Use the Android Photo Picker** (`ActivityResultContracts.PickVisualMedia`), which requires zero permissions.
  - Broad permissions are restricted strictly to apps whose core functionality requires persistent broad media access (galleries, photo editors, backup apps), with Play Console justification.
- **Foreground Services (FGS):**
  - Must declare explicit `android:foregroundServiceType` in `AndroidManifest.xml` matching actual runtime behavior (`camera`, `microphone`, `location`, `connectedDevice`, `dataSync`, etc.).
  - Must complete Play Console **App content** declaration detailing the type, user feature, deferral impact, and a **link to a demonstration video**.
- **Exact Alarms (`SCHEDULE_EXACT_ALARM` / `USE_EXACT_ALARM`):**
  - Strictly limited to apps whose core function requires exact timing (alarm clocks, timers, calendar/reminders).
- **Background Location (`ACCESS_BACKGROUND_LOCATION`):**
  - Requires core functionality justification (never for ads/analytics), a **prominent in-app disclosure** before requesting runtime permission, and a Play Console **Permissions Declaration Form + video demo**.
- **SMS & Call Log (`READ_SMS`, `SEND_SMS`, `READ_CALL_LOG`, `WRITE_CALL_LOG`):**
  - Generally limited to the default SMS/phone/assistant handler (narrow exceptions apply). Prefer SMS Retriever API for OTP.
- **Health Connect & Health Apps:**
  - Mandatory **Health Apps declaration** in Play Console for any health/fitness features.
  - Strictly forbidden to sell health data, share with data brokers, or use it for ads, credit scoring, insurance, or employment/lending.

### Families Policy & Advertising ID (`AD_ID`)
- Applies whenever target audience includes children (*Children only* or *Mixed audience*), or if visual style/theme appeals primarily to children.
- **Children-only apps:** Must **not** transmit `AD_ID`/AAID or persistent identifiers (IMEI, IMSI, MAC, Build/SIM Serial). Strip `com.google.android.gms.permission.AD_ID` from merged manifests (`tools:node="remove"`).
- **Mixed-audience apps:** Implement a **neutral age screen**. Treat children and unknown-age users with full child privacy restrictions (no `AD_ID`, no personalized ads).
- **Ads in Families apps:** Only **Families Self-Certified Ads SDKs**, **non-personalized ads only**, age-appropriate content. Interrupting ads must be closeable/skippable within **5 seconds**.

### Better Ads Experiences (General Audience)
- **No Unexpected Launch Interstitials:** Never pop up full-screen interstitials on launch, before splash/loading screens, mid-gameplay, or immediately upon tapping "Start"/"Next Level". Show only at natural breaks (between levels, post-score screens).
- **15-Second Closeability Rule:** Interrupting interstitials must offer a close button or auto-dismiss within **15 seconds**.
- **Edge-to-Edge Trap:** Ensure Android edge-to-edge UI/navigation bars do not overlap the ad close (`X`) button.
- **Sources:**
  - [Photo & Video Permissions](https://support.google.com/googleplay/android-developer/answer/14115180)
  - [Foreground Service Declarations](https://support.google.com/googleplay/android-developer/answer/13392821)
  - [Families Policy](https://support.google.com/googleplay/android-developer/answer/9893335)
  - [Better Ads Policy](https://support.google.com/googleplay/android-developer/answer/9857753)

---

## 4. Monetization & Billing

### Google Play Billing Library Deprecation Schedule
| Library Version | New App & Update Deadline | Extension Deadline |
| :--- | :--- | :--- |
| **Version 6** | August 31, 2025 | November 1, 2025 |
| **Version 7** | **August 31, 2026** | **November 1, 2026** |
| **Version 8** | **August 31, 2027** | **November 1, 2027** |
| **Version 9** | August 31, 2028 | November 1, 2028 |

- **Source:** [Play Billing Library Release & Deprecation Schedule](https://developer.android.com/google/play/billing/deprecation-faq)

### Service Fees & Unbundled Model (EEA / DMA & Rollouts)
Google has moved toward an **unbundled model** in EEA (EU DMA), UK, US, and rolling regions:
1. **Service Fee:** Applies to every transaction (Play Billing, alternative billing, or external web link).
2. **Billing Fee:** Additional fee charged only when using Google Play's native checkout.
- **EEA (DMA) Rates:**
  - **Auto-renewing subscriptions & first $1M/year tier:** **10%** service fee + **5%** Play Billing fee = **15%** total (or 10% + payment processor fee with alternative billing).
  - **Standard (> $1M/year):** Typically **20%** (new installs) / **25%** (existing installs) service fee + applicable billing fee.
- **Alternative Billing (EEA):** Requires registered business entity, eligible EEA users only, PCI-DSS compliance if handling cards directly, localized support/disputes, and transaction reporting via Play Developer APIs.

### Subscriptions & Cancellation Rules
- **Purchase Acknowledgement:** Must call `acknowledgePurchase()` (client or backend) within **3 days**, or Google Play automatically refunds and revokes the purchase.
- **Cancellation Flow:** Users cancel natively via Google Play (deep-linkable from inside the app). Backend uses `purchases.subscriptionsv2.get` / `cancel`.
- **Source:** [EEA Alternative Billing / Service Fees](https://support.google.com/googleplay/android-developer/answer/12348241)

---

## 5. Game-Specific Rules

1. **IARC Content Ratings:** Mandatory questionnaire. Accurately disclose violence, language, user-to-user chat, **simulated gambling**, and **loot boxes / randomized in-game purchases**.
2. **Loot Boxes & Probability Disclosure:** Randomized virtual items purchased with real money **or premium virtual currency bought with real money** must disclose **exact odds/probabilities prior to purchase**, in close proximity to the purchase UI.
3. **Simulated Gambling / Social Casino:** Allowed if no real-world cash-out value. Must **not** link to, promote, or cross-promote real-money gambling apps/sites.
4. **Real-Money Gaming (RMG) / Gambling:** Prohibited unless pre-approved via Google's Gambling Application process with valid local licenses, geo-gating, age-gating, responsible gambling disclosures, **AO / regional equivalent rating**, and free-to-download without Play Billing.
5. **Blockchain / NFTs:** Must not function as speculative investments or unapproved random-drop gambling loops.
6. **Ads Placement & Frequency:** Natural breaks only; closeable within **15s** (**5s** for kids); no unexpected launch/mid-action interstitials.
7. **Play Games Services (Optional):** Leaderboards, achievements, cloud saves, automatic sign-in.
- **Sources:**
  - [Gambling Policy](https://support.google.com/googleplay/android-developer/answer/9877032)
  - [Blockchain-Based Content Policy](https://support.google.com/googleplay/android-developer/answer/13734525)

---

## 6. Store Listing & Assets

### Text Limits
| Field | Max Length | Rules |
| :--- | :--- | :--- |
| **App Title / Name** | **30 chars** | Brand-first; no keyword stuffing or misleading claims |
| **Short Description** | **80 chars** | Concise core value proposition |
| **Full Description** | **4,000 chars** | Detailed features; no keyword spam or competitor bashing |
| **Release Notes ("What's New")** | **500 chars** / language | Summary of changes |

### Graphic Asset Specifications
| Asset | Dimensions | Format | Key Rules |
| :--- | :--- | :--- | :--- |
| **App Icon** | **512 × 512 px** | 32-bit PNG (alpha allowed), max 1 MB | Do **not** bake rounded corners/drop shadows. No `#1`, `Free`, `Sale`, or price badges |
| **Feature Graphic** | **1024 × 500 px** | JPEG or 24-bit PNG (**no alpha**) | Mandatory. Keep text/logo away from outer ~15% margin and dead center (play button overlay) |
| **Phone Screenshots** | **Min 2 / Max 8** (rec. **1080 × 1920 px**) | JPEG or 24-bit PNG (**no alpha**) | Sides 320–3,840 px; aspect ratio **2:1 or narrower** |
| **Tablet Screenshots** (7" & 10") | Min 4 rec. (up to 8 each) | JPEG or 24-bit PNG (**no alpha**) | 16:9 or 9:16; sides 320–3,840 px (up to 7,680 px) |
| **Android TV Banner** | **1280 × 720 px** | JPEG or 24-bit PNG | Required if supporting Android TV |

---

## 7. Step-by-Step Publishing Process

1. **Create & Verify Developer Account:** Pay $25 fee, complete identity verification (and D-U-N-S + website verification for Organizations).
2. **Create App in Play Console:** Choose app/game, free/paid, default language, accept declarations.
3. **Complete "Set Up Your App" Dashboard Tasks:**
   - Privacy Policy URL
   - App access (valid reviewer/test credentials if login required)
   - Ads declaration
   - Content rating (IARC)
   - Target audience & content (Families Policy trigger)
   - Data Safety form (plus account deletion web URL if accounts exist)
   - Health apps, Financial features, Foreground Service / Restricted Permission declarations (with demo video if applicable)
4. **Configure Store Listing:** Icon, feature graphic, screenshots, title, short/full description, localized listings.
5. **Enroll in Play App Signing & Build `.aab`:** Target API 36 (mobile), Billing Library v8+, 64-bit native libs, 16 KB page alignment check.
6. **Upload to Testing Track:**
   - **Internal Testing** (up to 100 testers; sanity check only, *does not count* toward 14-day gate).
   - **Closed Testing** (*mandatory* for new personal accounts: 12+ opted-in testers continuously for 14 days).
   - **Open Testing** (optional public beta).
7. **Review Pre-launch Report & Android Vitals:** Fix crashes, ANRs, security warnings, and edge-to-edge layout issues.
8. **Integrate Play Integrity API (Recommended):** Protect sensitive APIs/IAPs against tampering and piracy.
9. **Apply for Production Access** (if personal account created after Nov 13, 2023): Submit questionnaire after the 14-day closed test.
10. **Production Rollout (Staged):** Start at **1%–5%**, monitor Android Vitals, expand to 20% → 50% → 100%.
