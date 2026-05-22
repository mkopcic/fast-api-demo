# FastAPI Full-Stack Demo

Full-stack web aplikacija bazirana na [fastapi/full-stack-fastapi-template](https://github.com/fastapi/full-stack-fastapi-template), prilagođena za Laragon + MySQL na Windowsu (bez Dockera).

**Live URL:** https://python-fast-api-demo.test

---

## Stack

| Komponenta | Tehnologija |
|---|---|
| Backend | Python 3.14, FastAPI, SQLModel, uvicorn |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, shadcn/ui |
| Baza | MySQL 8.4 (`fastapi_app`) |
| Auth | JWT (PyJWT, argon2/bcrypt) |
| ORM | SQLAlchemy 2.0 + Alembic migracije |
| Server | Apache 2.4 (reverse proxy) |

---

## Pokretanje

### 1. Backend (potrebno svaki put)

```powershell
$env:Path = "$env:USERPROFILE\.local\bin;" + $env:Path
cd C:\laragon\www\python-fast-api-demo\backend
uv run uvicorn app.main:app --host 0.0.0.0 --port 8001
```

Ili dvoklikom na `start-backend.ps1`.

### 2. Apache

Mora biti pokrenut u Laragonu (normalno je uvijek pokrenut).

---

## URL-ovi

| URL | Opis |
|---|---|
| https://python-fast-api-demo.test | Frontend (React SPA) |
| https://python-fast-api-demo.test/docs | Swagger UI (API dokumentacija) |
| https://python-fast-api-demo.test/redoc | ReDoc (API dokumentacija) |
| https://python-fast-api-demo.test/api/v1/ | REST API root |

---

## Pristup

- **Email:** `admin@example.com`
- **Password:** `admin123`

---

## Struktura

```
python-fast-api-demo/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI app
│   │   ├── models.py        # SQLModel modeli + UUIDType za MySQL
│   │   ├── crud.py          # DB operacije
│   │   ├── core/
│   │   │   ├── config.py    # Settings iz .env
│   │   │   └── db.py        # Engine + init_db
│   │   └── alembic/
│   │       └── versions/    # 5 migracija (prilagođene za MySQL)
│   └── pyproject.toml
├── frontend/
│   ├── src/                 # React source
│   └── dist/                # Production build (Apache servira odavde)
├── .env                     # Konfiguracija
├── start-backend.ps1        # Startup skripta za backend
├── fast-api-demo.md         # Detaljna tehnička dokumentacija
└── README.md                # Ovaj fajl
```

---

## Prilagodbe od originalnog templatea

Original koristi PostgreSQL i Docker. Za Laragon + MySQL napravljene su sljedeće izmjene:

### Backend (`pyproject.toml`)
```diff
- "psycopg[binary]>=3.1.13"
+ "pymysql>=1.1.0"
```

### Config (`backend/app/core/config.py`)
- Zamijenjeni `POSTGRES_*` fieldi s `MYSQL_*`
- `SQLALCHEMY_DATABASE_URI` gradi `mysql+pymysql://` URL

### Modeli (`backend/app/models.py`)
Dodan `UUIDType` — custom SQLAlchemy TypeDecorator koji UUID čuva kao `VARCHAR(36)` string s crticama i transparentno konvertira između `str` i `uuid.UUID`:
```python
class UUIDType(sa.TypeDecorator):
    impl = sa.String(36)
    def process_bind_param(self, value, dialect):
        return str(value) if isinstance(value, uuid.UUID) else value
    def process_result_value(self, value, dialect):
        return uuid.UUID(value) if value else None
```

### Alembic migracije
Dvije migracije repisane za MySQL:
- `d98dd8ec85a3` — UUID migracija: uklonjen `CREATE EXTENSION uuid-ossp`, `postgresql.UUID` → `sa.String(36)`, `uuid_generate_v4()` → `UUID()`
- `1a31ce608336` — cascade delete: `sa.UUID()` → `sa.String(36)`

### Apache vhost
`C:\laragon\etc\apache2\sites-enabled\auto.python-fast-api-demo.test.conf` — proxy konfiguracija umjesto statičnog servinga.

`C:\laragon\bin\apache\httpd-2.4.66-260223-Win64-VS18\conf\httpd.conf` — odkommentirani `mod_proxy` i `mod_proxy_http`.

---

## Razvoj

### Instalacija od nule

```powershell
# Instalirati uv (jednom)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Dependencije
$env:Path = "$env:USERPROFILE\.local\bin;" + $env:Path
uv sync --directory backend

# Baza
& "C:\laragon\bin\mysql\mysql-8.4.3-winx64\bin\mysql.exe" -u root -e "CREATE DATABASE IF NOT EXISTS fastapi_app CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
cd backend
uv run alembic upgrade head

# Frontend
cd ..\frontend
npm install
npm run build
```

### Pokretanje frontend dev servera (hot reload)

```powershell
cd frontend
npm run dev
# → http://localhost:5173
```

Za dev mode frontend, u `.env` postaviti:
```
FRONTEND_HOST=http://localhost:5173
BACKEND_CORS_ORIGINS="http://localhost:5173,https://python-fast-api-demo.test"
```

---

## Poznati problemi

- `fastapi run` puca na Windowsu zbog Unicode/emoji outputa — koristiti `uvicorn` direktno
- Backend treba biti ručno pokrenut (nije Windows service)
- Nakon promjene `.env` treba restartati backend
