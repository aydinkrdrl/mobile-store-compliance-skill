# Store Rejection Playbook & Ready-to-Use Templates (2026)

Use this playbook when diagnosing a Google Play or Apple App Store rejection, preparing **App Review Notes**, or setting up a compliant **Account Deletion** web page.

---

## 1. Fast Fix & Appeal Guide for Top Rejections

### Apple App Store
| Rejection Code | Root Cause | Fix & Resolution Center Response |
| :--- | :--- | :--- |
| **2.1 (App Completeness / Crash / Login)** | Missing demo account, IPv6/offline freeze, broken button, or crash on iPad. | Attach a working demo account (no blocking 2FA) + short screen recording demonstrating the full flow. Confirm tested on iPad + Airplane Mode. |
| **3.1.1 (IAP / Subscriptions / Loot Box)** | Missing Restore Purchases, unclear auto-renewal text, missing Terms/Privacy links, or hidden loot box odds. | Add Restore Purchases button + explicit price/period/renewal copy + live EULA & Privacy links on paywall; show exact odds directly on loot box purchase screen. |
| **4.2 (Minimum Functionality)** | Looks like a thin webview wrapper or static site. | Highlight native capabilities (offline caching, push notifications, haptics, native navigation, widgets, Game Center) in Review Notes; remove pure webview-only flows. |
| **4.3 (Spam / Reskin)** | Too similar to another app or unmodified template. | Document unique gameplay mechanics, original art/audio, and target audience differences; do not resubmit identical reskins. |
| **4.8 (Sign in with Apple)** | Uses Google/Facebook/X login without Sign in with Apple. | Add Sign in with Apple with equal visual prominence (or remove third-party social login and keep email/guest only). |
| **5.1.1(v) (Account Deletion / Forced Login)** | No in-app deletion, or forcing login when core features work without an account. | Add in-app **Delete Account** button (full deletion, not deactivation) + enable **Guest Mode** if account isn't strictly required. |
| **ITMS-91053 / 91061 (Privacy Manifest)** | Missing `PrivacyInfo.xcprivacy` or Required Reason API code. | Add `PrivacyInfo.xcprivacy` to Copy Bundle Resources with valid reason codes; update third-party SDKs (Firebase, AdMob, Unity Ads, etc.) to manifest-signed versions. |
| **ITMS-90717 (App Icon Alpha)** | `1024×1024` icon contains transparency/alpha channel. | Flatten icon onto an opaque background (RGB, no alpha) and re-archive. |

### Google Play Store
| Rejection Reason | Root Cause | Fix & Appeal Action |
| :--- | :--- | :--- |
| **12 Testers / 14 Days Closed Test** | Personal account (< Nov 13, 2023 exempt) had < 12 continuous opted-in testers or low engagement. | Recruit 15–20 real testers for buffer, keep active 14 consecutive days, collect real feedback, then explain specific bug fixes made in the Production questionnaire. |
| **READ_MEDIA_IMAGES / VIDEO** | Declared broad media permissions for one-off photo upload. | Remove permissions and switch to **Android Photo Picker** (`PickVisualMedia`). Check merged manifest for third-party libraries re-adding them. |
| **Account Deletion Policy** | Missing in-app deletion or broken/generic web deletion URL. | Add in-app Delete Account flow + dedicated public web URL naming your app/developer with a real deletion form/instructions. |
| **Data Safety Mismatch** | Embedded SDK (AdMob, Firebase, AppsFlyer) collects device ID/analytics not declared in Data Safety. | Audit every SDK's official Play Data Safety guide and update the Play Console Data Safety form to match 100%. |
| **Foreground Service (FGS)** | Missing `android:foregroundServiceType` or missing Play Console video demo. | Declare exact FGS type in manifest and submit a short screen recording showing the user-initiated flow in Play Console App Content. |

---

## 2. Copy-Paste Template: App Review Notes (Apple & Google)

```text
Demo Account Credentials:
- Email / Username: reviewer@yourdomain.com
- Password: [StrongDemoPassword123!]
(No 2FA or SMS verification required for this test account.)

How to Test Core Features & Purchases:
1. Guest Play is available directly from the launch screen (or sign in using the demo account above).
2. In-App Purchases / Subscriptions can be tested via [Settings > Shop / Premium] using Sandbox / Play License Testing.
3. "Restore Purchases" is located at [Settings > Restore Purchases].
4. Account Deletion is located at [Settings > Account > Delete Account] and permanently deletes user data.
5. [If Loot Boxes] Drop rates/odds are displayed via the "Odds" info button directly on the purchase screen.
6. [If EEA Ads] Privacy/Ad Consent options are located at [Settings > Privacy Options].
```

---

## 3. Minimal Template: Public Account Deletion Web Page (Google Play)

Host at `https://yourdomain.com/delete-account` and link it in Google Play Console **Data Safety**:

```markdown
# Account & Data Deletion — [Your App Name] by [Developer / Company Name]

## Option 1: Delete Directly Inside the App (Instant)
1. Open **[Your App Name]**.
2. Go to **Settings > Account > Delete Account**.
3. Confirm permanent deletion. Your account and associated data will be deleted immediately (or within 30 days).

## Option 2: Request Deletion via Web (Without Installing the App)
Email **support@yourdomain.com** with the subject `Account Deletion Request — [Your App Name]` from your registered email address (or submit our web form at [link]).

### Data Deleted vs. Retained
- **Deleted:** Profile info, email, login credentials, cloud save data, preferences.
- **Retained (if legally required):** Financial/tax transaction records retained for up to [X] years as required by applicable tax/fraud laws.
```
