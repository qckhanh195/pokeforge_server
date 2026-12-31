<div align="center">

<img src="./docs/assets/images/hero-banner.jpg" alt="PokéForge Server Hero Banner" width="100%" />

<br />
<br />

<img src="./docs/assets/images/pokeball-logo.svg" alt="PokéForge Logo" width="54" />

# PokéForge Server

**Clean, fast RESTful Backend API & Web Admin Portal for competitive Pokémon team building.**

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.1-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Firebase](https://img.shields.io/badge/Firebase_Auth-FFCA28?style=for-the-badge&logo=firebase&logoColor=black)](https://firebase.google.com/)
[![Render](https://img.shields.io/badge/Live_API-Render-46E3B7?style=for-the-badge&logo=render&logoColor=black)](https://pokeforge-server.onrender.com/api/v1/health)

<p align="center">
  <a href="https://pokeforge-server.onrender.com/api/v1/health">Live API</a> •
  <a href="https://qckhanh195.github.io/pokeforge_server/">Admin Portal</a> •
  <a href="https://github.com/qckhanh195/pokeforge_mobile">Mobile App</a> •
  <a href="https://qckhanh195.github.io/pokeforge_server/privacy-policy.html">Privacy Policy</a>
</p>

<br />

<!-- Visual Competitive Pokémon Showcase -->
<p align="center">
  <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/727.png" width="76" alt="Incineroar" />
  <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/1000.png" width="76" alt="Gholdengo" />
  <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/812.png" width="76" alt="Rillaboom" />
  <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/445.png" width="76" alt="Garchomp" />
  <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/987.png" width="76" alt="Flutter Mane" />
  <img src="https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/official-artwork/149.png" width="76" alt="Dragonite" />
</p>

</div>

---

## ✨ Overview

**PokéForge Server** powers the [PokéForge Mobile & Web App](https://github.com/qckhanh195/pokeforge_mobile). It serves structured competitive Pokémon data, meta Doubles rental teams, Firebase-authenticated trainer profiles, cloud-synced custom teams, and a lightweight Web Admin Dashboard.

| Feature | Description |
| :--- | :--- |
| 📖 **Pokédex & Game Data** | Paginated & searchable Pokémon stats, types, moves, abilities, held items, and natures. |
| 🏆 **Featured Doubles Teams** | Curated competitive teams with rental codes, archetypes, and Pokémon + item lineups. |
| 🛠️ **Cloud Team Builder** | Full CRUD for 6-slot teams including EVs, IVs, Natures, Tera Types, Held Items, and 4 Moves. |
| 🔐 **Firebase Authentication** | Secure Bearer ID Token verification (`firebase-admin`) + user account synchronization. |
| 🖥️ **Web Admin Dashboard** | Static GitHub Pages & Flask admin UI (`docs/`) to manage users, datasets, and teams. |

---

## 📡 Core API Endpoints

Base URL: `https://pokeforge-server.onrender.com/api/v1`

| Method | Endpoint | Auth | Purpose |
| :--- | :--- | :---: | :--- |
| `GET` | `/health` | Public | Server & database health check |
| `GET` | `/pokemon` | Public | Search, filter (`type`, `legendary`), sort & paginate Pokémon |
| `GET` | `/pokemon/<id>` | Public | Detailed Pokémon stats, types, and abilities |
| `GET` | `/moves` · `/abilities` · `/items` · `/natures` | Public | Competitive reference catalogs |
| `GET` | `/featured-teams` | Public | Featured Doubles meta teams & rental codes |
| `POST` | `/auth/sync` | Bearer | Verify Firebase ID Token & sync user account |
| `GET/PATCH` | `/auth/me` | Bearer | Retrieve or update current trainer profile |
| `GET/POST` | `/teams` | Bearer | List or create custom 6-Pokémon competitive teams |
| `PUT/DELETE` | `/teams/<id>` | Bearer | Update or remove a saved team |
| `GET/POST/DELETE` | `/favorites` | Bearer | Manage favorite Pokémon list |

---

## 🚀 Quick Start

### 1. Clone & Install Dependencies

```bash
git clone https://github.com/qckhanh195/pokeforge_server.git
cd pokeforge_server

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and fill in your PostgreSQL and Firebase credentials:

```env
FLASK_APP=run.py
FLASK_DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://admin:your-password@localhost:5432/pokeforge
FIREBASE_CREDENTIALS=instance/firebase-adminsdk.json
```

### 3. Migrate Database & Run

```bash
flask db upgrade
python run.py
```

The API will be available at `http://127.0.0.1:5000/api/v1/health`.

---

## 🗂️ Project Structure

```text
pokeforge_server/
├── app/
│   ├── auth/            # Firebase Admin token verification & decorators
│   ├── models/          # SQLAlchemy models (Pokemon, Move, Item, Team, User)
│   ├── repositories/    # Database query layer
│   ├── routes/          # REST API blueprints (/api/v1/*)
│   └── services/        # Business logic & dataset importers
├── docs/                # GitHub Pages Admin UI, hero assets & Privacy Policy
├── migrations/          # Alembic / Flask-Migrate database migrations
├── scripts/             # Dataset import, PokéAPI enrichment & admin helpers
└── run.py               # Application entry point
```

---

## 🛡️ Privacy & Disclaimer

- **Privacy Policy:** Available at [`docs/privacy-policy.html`](./docs/privacy-policy.html) and [`/privacy-policy`](https://pokeforge-server.onrender.com/privacy-policy).
- **Fan-Made Notice:** PokéForge is an unofficial, non-commercial fan project. Pokémon and all respective character names and sprites are trademarks & © of Nintendo, Creatures Inc., GAME FREAK Inc., and The Pokémon Company.

<div align="center">
  <sub>Built with ❤️ for the Competitive Pokémon Community · MIT License</sub>
</div>
