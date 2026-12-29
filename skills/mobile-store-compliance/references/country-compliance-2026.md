# Country-Specific App & Game Store Compliance Guide (2026)

Publishing globally ("Select All Countries") without checking country-specific regulations is one of the fastest ways to trigger **regional takedowns, review delays, or legal fines**. Use this matrix during pre-launch country selection and compliance audits.

---

## Quick Decision Matrix (Geo-Exclusion vs. Local Compliance)

| Country / Region | Main Trigger | What Happens If Ignored | Pragmatic Indie Action |
| :--- | :--- | :--- | :--- |
| **China (Mainland)** | **MIIT ICP Filing** (ALL apps on iOS China) + **NPPA ISBN License** (games) + CAC AI / Security Assessment | App rejected or removed from China App Store (Google Play is not officially active in Mainland China) | **Exclude Mainland China** unless working with a licensed local Chinese publishing partner |
| **Vietnam** | **MIC / ABEI Game License** (Decree 147/2024/ND-CP) for ALL games | Apple & Google actively remove or block unlicensed games in Vietnam | **Exclude Vietnam** for games unless partnering with a licensed Vietnamese entity |
| **Belgium & Netherlands** | **Paid randomized loot boxes** | Treated as illegal gambling under national law | **Disable paid loot boxes via geo-flag** in BE/NL or exclude BE/NL |
| **Australia** | **Paid loot boxes** or **simulated gambling** | Loot boxes force **M (15+)** minimum; simulated gambling forces **R18+** | Disclose accurately in IARC/Apple rating; expect M / R18+ auto-classification |
| **United States** | **COPPA (<13)**, **CCPA/CPRA**, **State Age Verification Laws** (TX SB 2420, UT, LA, CA, AL) | Non-compliance with minor consent / age-bracket restrictions | Honor **Google Play Age Signals API** & Apple age-range signals; add CA privacy opt-out if selling/sharing data |
| **European Union (EEA)** | **GDPR**, **EU DSA Trader Status**, **EU DMA**, **Google UMP (TCF v2.2)** | App removed from EU App Store (missing DSA); AdMob/ad serving blocked (missing CMP) | Declare DSA Trader Status; integrate Google UMP + in-game "Privacy Options" button |
| **United Kingdom** | **UK Online Safety Act (Ofcom)** + UK GDPR + UMP | 18+ / UGC apps face takedown/fines if relying on weak birthdate self-entry | Use OS/store age assurance signals + robust UGC moderation & reporting |
| **Japan** | **MSCA** (late 2025: alt stores/billing), **Kompu Gacha ban**, **Funds Settlement Act** | Kompu Gacha ("complete set" gacha) is illegal; >¥10M unused paid currency triggers escrow rules | Never build Kompu Gacha mechanics; monitor paid-currency liability if scaling in JP |
| **South Korea** | **GRAC** age ratings, **Statutory Loot Box Odds Law**, Telecom Business Act (alt billing) | Fines/takedowns for hidden or inaccurate drop rates; GRAC-19 adult verification blocks | Disclose exact drop rates in-game & store; complete GRAC mapping properly |
| **India** | **DPDP Act**, **RBI Recurring E-Mandate**, **State RMG/Fantasy bans** | Subscription billing failures without RBI compliance; RMG blocked in restricted states | Use Play/Apple native billing for INR subscriptions; geo-block restricted states for RMG |
| **Brazil** | **LGPD** (data privacy) + **ClassInd** age rating | Rating mismatch or privacy notice gaps | Complete IARC/Apple ClassInd mapping + Portuguese privacy policy if localized |
| **Saudi Arabia / GCC** | **GAMR** (Saudi) & cultural/gambling/explicit content norms | Geo-takedown for gambling, alcohol, or culturally prohibited themes | Review content/themes carefully or geo-exclude if incompatible |
| **Turkey** | **KVKK** (Aydınlatma Metni & Açık Rıza) + **W-8BEN / W-8BEN-E** (for TR devs) | Missing KVKK disclosures locally; **30% US tax withholding** if W-8BEN not filed | Provide Turkish KVKK privacy notice if targeting TR; file W-8BEN/W-8BEN-E before monetizing |
| **Russia & Belarus** | **Sanctions / Billing Suspension** | Paid apps, IAPs, and developer payouts are suspended on both Google Play & Apple App Store | Do not rely on RU/BY monetization; review store sanction notices before publishing |

---

## Detailed Notes on High-Impact Regions

### 1. China (Mainland)
- **ICP Filing (MIIT):** Mandatory for **all apps** (not just games) on the China App Store. Requires a mainland Chinese legal entity and China-hosted backend domains.
- **Game ISBN (NPPA):** Mandatory for games with monetization (and enforced broadly across iOS/local Android stores).
- **Security & AI Filings:** Apps with chat/UGC/encryption require Security Assessments; generative AI models require Cyberspace Administration of China (CAC) filing references in App Store Connect.

### 2. Vietnam (Games)
- Under **Decree 147/2024/ND-CP**, foreign game developers cannot self-publish games directly in Vietnam; they must partner with a licensed Vietnamese publisher holding an **ABEI / MIC G1–G4 game approval code**, integrate local payment/data compliance, and enforce minor playtime caps.

### 3. United States (State Age Laws & Privacy)
- **OS/Store Age Signals:** Following **Texas (SB 2420)**, **Utah**, **Louisiana**, and phased rollouts in **California** and **Alabama**, age verification and parental consent are shifting to the store/OS layer. Integrate/honor **Google Play Age Signals API** and Apple's age-range frameworks rather than relying solely on self-entered birthdates.
- **COPPA & CCPA/CPRA:** Strict child data rules (<13) and California "Do Not Sell or Share My Personal Information" / data deletion rights.

### 4. Japan (MSCA & Gacha Law)
- **Mobile Software Competition Act (MSCA, effective late 2025):** Opens iOS and Android in Japan to notarized alternative app marketplaces and alternative in-app payment processors (similar to EU DMA).
- **Kompu Gacha (Complete Gacha) Ban:** Requiring players to collect a complete set of randomized paid gacha items to unlock a rare grand prize is **illegal** in Japan.
- **Funds Settlement Act:** If players hold > ¥10 million in unused paid virtual currency at reporting periods, statutory registration/escrow obligations apply.

### 5. Australia & Europe (Loot Boxes & Online Safety)
- **Australia:** Paid loot boxes / chance-based monetization require a minimum **M (15+)** rating; simulated gambling forces **R18+**.
- **Belgium & Netherlands:** Paid randomized loot boxes are enforced as illegal gambling—either disable paid loot boxes for BE/NL users or exclude those storefronts.
- **UK Online Safety Act:** Platforms hosting UGC, chat, or 18+ content must use "highly effective" age assurance (simple birthdate pickers are non-compliant).

### 6. Tax & Storefront Setup for International Indie Developers (e.g., Turkey / EU)
- **US Tax Treaty (W-8BEN / W-8BEN-E):** Always submit in Google Payments and App Store Connect *before* launching paid apps/IAPs so US-sourced sales use your country's tax treaty rate instead of default **30% withholding**.
- **VAT / Sales Tax:** Google Play and Apple App Store act as Merchant of Record in most regions (collecting and remitting local VAT/GST such as Turkey's KDV directly on consumer purchases). Consult a local CPA for export-of-services invoicing to Google Ireland / Apple Distribution International.
