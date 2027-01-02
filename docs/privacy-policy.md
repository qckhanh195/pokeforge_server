# Privacy Policy

Effective December 31, 2026 · Package: `com.pokeforge.pokeforge_mobile`

This policy describes what data the PokeForge mobile and web application ("PokeForge") collects, how it is used, and how you can delete it.

You can use the Pokédex, Type Chart, Featured Teams, and Team Builder without registering an account. We do not run ads, embed advertising SDKs, or sell user data.

## 1. Data We Collect

| Category | Data | Where It Lives |
| :--- | :--- | :--- |
| **Account (optional)** | Email address, display name, avatar URL, and Firebase UID when you sign in with Email/Password or Google. | Firebase Auth & PokeForge PostgreSQL database. |
| **App preferences & teams** | Saved Pokémon teams (EVs, IVs, moves, items, natures), favorite Pokémon IDs, theme setting, and offline Pokédex cache. | Locally on your device (`SharedPreferences`), or synced to your account if signed in. |
| **Standard HTTP logs** | IP address, user-agent, and request timestamp sent during normal API requests. | Transient server logs on Render for security and debugging. |

PokeForge does not access your location, contacts, camera, microphone, photos, SMS, or device advertising identifiers.

## 2. Android Permissions

The Android build requests standard network permissions: `android.permission.INTERNET`, `android.permission.ACCESS_NETWORK_STATE`, and `android.permission.ACCESS_WIFI_STATE`, used to check connectivity, fetch Pokédex data, sprites, and featured teams, and authenticate optional user accounts.

## 3. How Data Is Used

- Deliver Pokédex records, move learnsets, abilities, items, and featured competitive teams.
- Authenticate your account and sync your saved teams and profile across sessions.
- Diagnose server errors and prevent API abuse.

## 4. Third-Party Services

- **Google Firebase Authentication** — handles sign-in and password security (https://firebase.google.com/support/privacy).
- **Render** — hosts the PokeForge backend API over HTTPS (https://render.com/privacy).
- **PokéAPI & GitHub** — public endpoints used to load Pokémon move learnsets and static sprites (https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).

## 5. Security & Retention

All traffic between the app, Firebase, and the PokeForge API uses HTTPS/TLS. Passwords are verified directly by Firebase Authentication and are never stored on our servers. Local data stays on your device until you clear app data or uninstall the app; server account records are kept while your account remains active.

## 6. Deleting Your Data

- **Local data:** Clear the app's storage in Android Settings or uninstall PokeForge.
- **Registered account:** Email `qckhanh205@gmail.com` from the email address tied to your account with the subject `PokeForge Account Deletion`. Account and team records are permanently removed within 7 business days.

## 7. Children's Privacy

PokeForge is not directed at children under 13 and does not knowingly collect personal information from children under 13. If you believe a child has registered an account, contact `qckhanh205@gmail.com` and we will delete the account promptly.

## 8. Non-Affiliation Notice

PokeForge is an unofficial, non-commercial fan utility. Pokémon and all related character names and assets are trademarks and copyrights of Nintendo, Creatures Inc., GAME FREAK Inc., and The Pokémon Company.

## 9. Changes & Contact

If this policy changes, we will update the effective date at the top of this page. For questions or data requests, contact:

- Email: qckhanh205@gmail.com
- Source: https://github.com/23t1020028-cloud/pokeforge_mobile
