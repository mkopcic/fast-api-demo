# FastAPI Full-Stack Demo — Kompletna dokumentacija

**URL:** https://python-fast-api-demo.test  
**Repo:** https://github.com/fastapi/full-stack-fastapi-template  
**Datum instalacije:** 2026-05-22

---

## Što je ovo

Full-stack web aplikacija iz FastAPI officialnog templatea. Sastoji se od:
- **Backend** — Python FastAPI REST API, port 8001, radi kao uvicorn proces
- **Frontend** — React + TypeScript + Vite, buildano kao statični fajlovi
- **Baza** — MySQL, baza `fastapi_app`
- **Apache** — servira frontend + proxira `/api/*` na backend

---

## Struktura projekta

```
C:\laragon\www\python-fast-api-demo\
├── backend/                  ← FastAPI Python app
│   ├── app/
│   │   ├── main.py           ← FastAPI entry point
│   │   ├── core/
│   │   │   ├── config.py     ← Settings (čita .env)
│   │   │   └── db.py         ← SQLAlchemy engine + init_db
│   │   ├── api/              ← API rute
│   │   ├── models.py         ← SQLModel modeli (User, Item)
│   │   ├── crud.py           ← DB operacije
│   │   └── alembic/
│   │       └── versions/     ← 5 migracija (sve prilagođene za MySQL)
│   └── pyproject.toml        ← Python dependenciji
├── frontend/
│   ├── src/                  ← React source
│   └── dist/                 ← Build output (Apache servira odavde)
├── .env                      ← Konfiguracija (baza, superuser, secret)
├── .venv/                    ← Python virtualenv (uv ga napravio)
├── start-backend.ps1         ← Skripta za pokretanje backenda
└── fast-api-demo.md          ← Ovaj dokument
```

---

## Konfiguracija (.env)

Datoteka: `C:\laragon\www\python-fast-api-demo\.env`

```env
DOMAIN=python-fast-api-demo.test
FRONTEND_HOST=https://python-fast-api-demo.test
ENVIRONMENT=local
PROJECT_NAME="FastAPI Demo"
STACK_NAME=python-fast-api-demo
BACKEND_CORS_ORIGINS="https://python-fast-api-demo.test,http://localhost:5173"
SECRET_KEY=supersecretkey1234567890abcdef
FIRST_SUPERUSER=admin@example.com
FIRST_SUPERUSER_PASSWORD=admin123

MYSQL_SERVER=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DB=fastapi_app
```

---

## Baza podataka

**MySQL baza:** `fastapi_app`  
**Tablice:** `user`, `item`, `alembic_version`

### Pokretanje migracija (ako treba iznova)
```powershell
$env:Path = "$env:USERPROFILE\.local\bin;" + $env:Path
cd C:\laragon\www\python-fast-api-demo\backend
uv run alembic upgrade head
```

### Inicijalizacija superusera (ako treba iznova)
```powershell
$env:Path = "$env:USERPROFILE\.local\bin;" + $env:Path
cd C:\laragon\www\python-fast-api-demo\backend
uv run python -c "from sqlmodel import Session; from app.core.db import engine, init_db; s = Session(engine); init_db(s); s.close(); print('OK')"
```

---

## Apache vhost

**Datoteka:** `C:\laragon\etc\apache2\sites-enabled\auto.python-fast-api-demo.test.conf`

Što radi:
- Port 80 → redirect na HTTPS
- Port 443 → servira `frontend/dist` kao React SPA
- `/api/*` → proxy na `http://127.0.0.1:8001/api`
- `/docs` → proxy na `http://127.0.0.1:8001/docs` (Swagger UI)
- `/redoc` → proxy na `http://127.0.0.1:8001/redoc`
- `/openapi.json` → proxy na `http://127.0.0.1:8001/openapi.json`
- `FallbackResource /index.html` → React Router radi bez 404

### Proxy moduli u Apache httpd.conf
**Datoteka:** `C:\laragon\bin\apache\httpd-2.4.66-260223-Win64-VS18\conf\httpd.conf`

Odkommentirani redovi (bili su zakomentirani):
```apache
LoadModule proxy_module modules/mod_proxy.so
LoadModule proxy_http_module modules/mod_proxy_http.so
```

**Nakon promjene httpd.conf potreban je Apache Reload u Laragonu** (klik Reload pored Apache u Laragon GUI).

---

## Pokretanje backenda

Backend se **ne pokreće automatski** — mora se ručno pokrenuti svaki put.

### Opcija 1 — PowerShell skripta
```powershell
C:\laragon\www\python-fast-api-demo\start-backend.ps1
```

### Opcija 2 — Direktno u terminalu
```powershell
$env:Path = "$env:USERPROFILE\.local\bin;" + $env:Path
cd C:\laragon\www\python-fast-api-demo\backend
uv run uvicorn app.main:app --host 0.0.0.0 --port 8001
```

### Opcija 3 — Autostart via Laragon Procfile
Dodati u `C:\laragon\usr\Procfile`:
```
FastAPI Demo: autorun powershell -NonInteractive -WindowStyle Hidden -File C:\laragon\www\python-fast-api-demo\start-backend.ps1
```

---

## Što je promijenjeno od originalnog templatea

Original je napravljen za **PostgreSQL + Docker**. Prilagodbe za Laragon + MySQL:

### 1. `backend/pyproject.toml`
```diff
- "psycopg[binary]<4.0.0,>=3.1.13",
+ "pymysql<2.0.0,>=1.1.0",
```

### 2. `backend/app/core/config.py`
- Uklonjen import `PostgresDsn`
- Zamijenjeni `POSTGRES_*` fieldi s `MYSQL_*` fieldima
- `SQLALCHEMY_DATABASE_URI` gradi `mysql+pymysql://` URL umjesto `postgresql+psycopg://`

### 3. Alembic migracije — 2 fajla prilagođena za MySQL

**`d98dd8ec85a3_edit_replace_id_integers...py`** (UUID migracija):
- Uklonjen `CREATE EXTENSION IF NOT EXISTS "uuid-ossp"` (PostgreSQL specifično)
- `postgresql.UUID(as_uuid=True)` → `sa.String(36)`
- `uuid_generate_v4()` → `UUID()` (MySQL built-in)
- `"user"` (PostgreSQL quoting) → `` `user` `` (MySQL quoting)
- FK constraint ime `item_owner_id_fkey` → `item_ibfk_1` (MySQL konvencija)

**`1a31ce608336_add_cascade_delete_relationships.py`**:
- `sa.UUID()` → `sa.String(36)`

### 4. Apache vhost
Originalni auto-generirani vhost je prepisan s proxy konfiguracijom.

---

## Pristup aplikaciji

| URL | Opis |
|-----|------|
| https://python-fast-api-demo.test | Frontend (React) |
| https://python-fast-api-demo.test/login | Login |
| https://python-fast-api-demo.test/docs | Swagger API docs |
| https://python-fast-api-demo.test/redoc | ReDoc API docs |

**Superuser:**
- Email: `admin@example.com`
- Password: `admin123`

---

## Instalacija od nule (ako treba ponoviti)

```powershell
# 1. Instalirati uv (jednom)
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# 2. Klonirati repo
cd C:\laragon\www\python-fast-api-demo
git clone https://github.com/fastapi/full-stack-fastapi-template.git .

# 3. Instalirati backend dependencije
$env:Path = "$env:USERPROFILE\.local\bin;" + $env:Path
uv sync --directory backend

# 4. Kreirati MySQL bazu
"C:\laragon\bin\mysql\mysql-8.4.3-winx64\bin\mysql.exe" -u root -e "CREATE DATABASE IF NOT EXISTS fastapi_app CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"

# 5. Pokrenuti migracije
cd backend
uv run alembic upgrade head
cd ..

# 6. Instalirati i buildati frontend
cd frontend
npm install
npm run build
cd ..

# 7. Pokrenuti backend
cd backend
uv run uvicorn app.main:app --host 0.0.0.0 --port 8001
```

---

## Poznati problemi

- `fastapi run` puca na Windowsu zbog emoji znaka u output-u (UnicodeEncodeError). Rješenje: koristiti `uvicorn` direktno.
- Backend treba biti pokrenut da `/api/*` rute rade. Ako nije pokrenut, Swagger i login neće raditi.

---

## Bugfix: UUID kompatibilnost s MySQL (post-install)

**Problem:** SQLAlchemy defaultno čuva UUID bez crtica (32 char hex), a MySQL `UUID()` funkcija vraća s crticama (36 char). Rezultat: auth token sadržavao UUID s crticama, DB query tražio bez crtica → "User not found".

**Rješenje:** Dodan `UUIDType` custom TypeDecorator u `backend/app/models.py` koji uniformno čuva i čita UUID kao `VARCHAR(36)` s crticama. Superuser obrisan i rekreiran s ispravnim formatom.

**UUID format u bazi:** `f504829a-f8bf-4789-bbe6-d0db65194686` (36 char, s crticama)
