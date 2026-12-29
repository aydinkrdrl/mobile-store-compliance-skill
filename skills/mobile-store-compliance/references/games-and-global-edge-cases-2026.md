# Mobile Games, Ads, AI Content & Global Edge Cases (2026)

This reference covers high-frequency rejection traps that hit mobile **games** and **indie/global releases** across both Google Play and Apple App Store.

---

## 1. Ad Monetization Privacy & Consent (EEA / UK / Switzerland)

- **Google-Certified CMP Mandatory:** If you serve ads (AdMob, Unity LevelPlay, AppLovin MAX, Unity Ads) to users in the **EEA, UK, or Switzerland**, you must integrate a **Google-certified Consent Management Platform** implementing **IAB TCF v2.2** (e.g., Google **UMP SDK**).
- **In-Game Privacy Settings Button:** You must provide a visible **"Privacy Options" / "Ad Settings"** button in your game's Settings menu so EEA/UK users can withdraw or change consent at any time.
- **`app-ads.txt`:** Publish a valid `app-ads.txt` file at the root of your developer website (`https://yourdomain.com/app-ads.txt`) matching your Store Console developer website URL. Missing/invalid `app-ads.txt` causes ad fill drops or AdMob/network holds.

---

## 2. Guest Mode & Optional Account Creation (Apple 5.1.1(v))

- **Do Not Force Login:** Under Apple Guideline 5.1.1(v), games and apps **cannot force users to create an account or sign in** unless account functionality is strictly necessary for core features (e.g., cross-device MMO or social platform).
- **Best Practice for Games:** Allow **Guest Play** out of the box (or seamless Game Center / Google Play Games sign-in), and offer optional account linking later for cloud save.

---

## 3. Intellectual Property (IP), Asset Store Reskins & Spam (Apple 4.3 / Google Repetitive Content)

- **Apple Guideline 4.3 (Spam) & Google Repetitive Content:** Publishing lightly reskinned templates (especially hypercasual/Unity Asset Store kits) or multiple near-identical apps from the same account triggers immediate rejections or account termination.
- **IP & Licensing (Apple 5.2 / Google Impersonation):**
  - Never use copyrighted characters, brand logos, celebrity likenesses, or trademarked game titles in store art, icons, or gameplay without written authorization.
  - Keep commercial license records for all third-party fonts, 3D models, audio, and music (Apple Review may request proof of rights).

---

## 4. Generative AI & UGC Compliance

- **Google Play AI-Generated Content Policy:** Any app/game that generates AI content (chat, images, NPC dialogue, avatars) must include **in-app reporting/flagging** for offensive outputs and guardrails against harmful/illegal content.
- **Apple Guidelines 1.2 & 5.1.1(i):**
  - User-generated content (chat, clans, usernames, leaderboards, AI outputs) requires **profanity/content filtering, user reporting, user blocking**, and timely moderation.
  - Sending user data to third-party AI APIs (OpenAI, Gemini, Anthropic, etc.) requires **clear disclosure and explicit user consent** before transmission.

---

## 5. Large Game Assets & Delivery Limits

| Store | Base Limit | Large Asset Solution |
| :--- | :--- | :--- |
| **Google Play** | **200 MB** compressed base module (`.aab`) | **Play Asset Delivery (PAD)** — up to **4 GB** total (install-time, fast-follow, on-demand). Legacy `.obb` expansion files are obsolete. |
| **Apple App Store** | **4 GB** app bundle (`.ipa`) | **On-Demand Resources (ODR)** or **Background Assets** for post-install downloads. Show clear download progress & Wi-Fi warning if downloading large packs (>200 MB). |

---

## 6. Safe Areas, Edge-to-Edge, iPad & Stability Thresholds

- **Android 15/16 Edge-to-Edge Enforcement:** Apps targeting API 35+ render edge-to-edge by default. Verify HUDs, bottom menus, and **ad close (`X`) buttons** respect system insets (`WindowInsets` / Unity `Screen.safeArea`) so nothing is obscured by gesture bars or cutouts.
- **iPad & Safe Area (Apple 2.4.1):** Even iPhone-only games must run cleanly in iPad compatibility mode without cropped UI. If iPadOS is enabled, test native iPad aspect ratios (4:3) and Dynamic Island/notch safe areas.
- **Offline / Poor Network Handling (Apple 2.1):** Launching in Airplane Mode or on slow/IPv6-only networks must **never** crash or freeze on an infinite loading spinner—display a clear error and Retry button.
- **Android Vitals Bad Behavior Thresholds:** Exceeding these degrades Play Store discovery and shows a public warning banner on your store listing:
  - **User-perceived crash rate:** `< 1.09%`
  - **User-perceived ANR rate:** `< 0.47%`
- **Transport Security:** Avoid cleartext HTTP (`android:usesCleartextTraffic="true"` on Android or `NSAllowsArbitraryLoads = YES` in iOS `Info.plist`). Use HTTPS/TLS everywhere.

---

## 7. Regional Distribution, Ratings & Tax Withholding

- **China Mainland (NPPA / ISBN):** Paid games or games with IAP distributed in China require an official Chinese government game license (ISBN). Exclude China in store availability if you do not hold one.
- **Local Rating Boards:** Completing IARC in Play Console and Apple's questionnaire covers most regions, but verify **South Korea (GRAC)** and **Brazil (ClassInd)** requirements if targeting those markets heavily (especially with loot boxes or simulated gambling).
- **Tax Forms (Non-US Developers, e.g., Turkey / EU):** Submit **W-8BEN** (Individual) or **W-8BEN-E** (Organization) in both Google Payments and App Store Connect *before* launching monetized apps to claim tax treaty benefits instead of default 30% US withholding.
