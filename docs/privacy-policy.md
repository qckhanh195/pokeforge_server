# Privacy Policy for PokéForge

**Effective Date:** December 31, 2026  
**Last Updated:** December 31, 2026  
**Application Name:** PokéForge (`com.pokeforge.pokeforge_mobile`)

Welcome to **PokéForge** ("we," "our," or "us"). This Privacy Policy explains how PokéForge collects, uses, stores, and protects your information when you use our mobile and web application (the "App"). By installing or using PokéForge, you agree to the practices described in this Privacy Policy.

---

## 1. Information We Collect

PokéForge is designed with privacy minimization in mind. You may use core features of the App—including browsing the Pokédex, viewing Featured Teams, checking the Type Chart, and building teams locally—as a **Guest** without creating an account.

### 1.1. Account Information (Optional)
If you choose to register or sign in (via Email/Password or Google Sign-In), we collect and process:
- **Email address**
- **Display name / Trainer profile details** (such as optional bio, trainer title, or favorite Pokémon type you choose to enter)
- **Profile avatar URL** (if provided by Google Sign-In or set by you)
- **Authentication identifiers** (Firebase UID and encrypted authentication tokens)

### 1.2. User-Generated & Local App Data
The following data is stored locally on your device using Android/iOS local preferences (`SharedPreferences`):
- Custom Pokémon teams (team names, rulesets, Pokémon slots, EV/IV spreads, natures, abilities, held items, and movesets)
- Favorite Pokémon list
- App preferences (such as Dark Mode / Light Mode)
- Cached public Pokédex data for faster loading and offline convenience

### 1.3. Automatically Transmitted Technical Data
When the App connects to our backend server or third-party content providers over the internet, standard HTTP request metadata (such as IP address, user-agent header, and request timestamps) is processed transiently to deliver API responses and maintain security. **We do not collect precise GPS location, contacts, camera, microphone, SMS, call logs, or advertising identifiers.**

---

## 2. Device Permissions

PokéForge requests only the minimum permission necessary to function:
- **`android.permission.INTERNET`**: Required to synchronize Pokédex data, moves, abilities, held items, and featured competitive teams, load Pokémon/item artwork, and authenticate optional user accounts.

---

## 3. How We Use Your Information

We use the information described above strictly to:
1. Provide, operate, and maintain PokéForge's Pokédex, Team Builder, and Featured Teams services.
2. Authenticate your optional user account and synchronize your trainer profile across sessions.
3. Save your custom teams, favorites, and UI preferences on your device.
4. Ensure service stability, prevent abuse, and troubleshoot technical errors.

**We do not sell, rent, or trade your personal data to third parties, and the App contains no third-party behavioral advertising SDKs.**

---

## 4. Third-Party Services

PokéForge integrates with the following trusted services to operate:

- **Google Firebase Authentication**: Used for secure Email/Password authentication and Google Sign-In.  
  Privacy Policy: https://firebase.google.com/support/privacy
- **PokéForge Backend API (`pokeforge-server.onrender.com`)**: Hosted on Render to serve competitive Pokémon data, featured teams, and authenticated profile synchronization over HTTPS.  
  Privacy Policy: https://render.com/privacy
- **PokéAPI & GitHub Raw Content (`pokeapi.co` / `raw.githubusercontent.com`)**: Public open-source APIs used to retrieve Pokémon move learnsets and static sprite images.  
  Privacy Policy: https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement

---

## 5. Data Storage, Security, and Retention

- **Security**: All network communication between PokéForge, Firebase Authentication, and our backend servers is encrypted in transit using HTTPS/TLS. Passwords are handled directly by Google Firebase Authentication and are never stored in plain text on our servers.
- **Retention**: Local data (teams, favorites, cached data) remains on your device until you clear the App's storage or uninstall the App. Account data is retained only while your account remains active.

---

## 6. Your Rights & Data Deletion

You have the right to access, update, export, or request deletion of your personal information at any time:
- **Edit Profile**: You can update your display name and profile details directly inside the **Profile** tab of the App.
- **Clear Local Data**: You can sign out in the App, delete individual teams in the Team Builder, or clear app storage / uninstall the App on your device to remove all locally stored data immediately.
- **Account Deletion Request**: To permanently delete your registered account and associated server records, please send an email from your registered address to **qckhanh205@gmail.com** with the subject `"PokéForge Account Deletion Request"`. Requests are processed within **7 business days**.

---

## 7. Children's Privacy

PokéForge does not knowingly collect personal identifiable information from children under the age of 13 without parental consent. If you are a parent or guardian and believe your child has provided personal information to us, please contact us at **qckhanh205@gmail.com** so we can promptly delete such information.

---

## 8. Intellectual Property & Fan-Made Disclaimer

PokéForge is an unofficial, non-commercial, fan-made competitive team-building and reference companion app. Pokémon, Pokémon character names, and related media are trademarks and copyrights of **Nintendo**, **Creatures Inc.**, **GAME FREAK Inc.**, and **The Pokémon Company**. PokéForge is not affiliated with, endorsed, sponsored, or specifically approved by any of these entities.

---

## 9. Changes to This Privacy Policy

We may update this Privacy Policy from time to time to reflect app improvements or legal requirements. Any changes will be posted on this page with an updated **"Last Updated"** date.

---

## 10. Contact Us

If you have any questions, concerns, or requests regarding this Privacy Policy or your data, please contact us:

- **Developer:** PokéForge Team
- **Email:** qckhanh205@gmail.com
- **Repositories:** https://github.com/qckhanh195/pokeforge_mobile · https://github.com/qckhanh195/pokeforge_server
