# Migracija: MySQL → PostgreSQL (originalna konfiguracija)

PostgreSQL je originalna baza za fastapi/full-stack-fastapi-template.
Ova dokumentacija opisuje sve promjene potrebne za povratak na PostgreSQL.

Laragon ima PostgreSQL pokrenut na portu **5432** — nema instalacije.

---

## Pregled promjena

| Datoteka | Što se mijenja |
|---|---|
| `backend/pyproject.toml` | `pymysql` → `psycopg[binary]` |
| `backend/app/core/config.py` | `MYSQL_*` → `POSTGRES_*`, MySQL DSN → PostgreSQL DSN |
| `backend/app/models.py` | Ukloniti `UUIDType`, vratiti čiste `uuid.UUID` fieldove |
| `backend/app/alembic/versions/d98dd8ec85a3_...py` | Vratiti originalnu PostgreSQL UUID migraciju |
| `backend/app/alembic/versions/1a31ce608336_...py` | Vratiti originalni `sa.UUID()` tip |
| `.env` | Zamijeniti `MYSQL_*` varijable s `POSTGRES_*` |

**Ukupno: 6 datoteka.**

---

## Korak po korak

### 1. `backend/pyproject.toml`

```diff
- "pymysql<2.0.0,>=1.1.0",
+ "psycopg[binary]<4.0.0,>=3.1.13",
```

---

### 2. `backend/app/core/config.py`

Dodati `PostgresDsn` u importove:

```diff
  from pydantic import (
      AnyUrl,
      BeforeValidator,
      EmailStr,
      HttpUrl,
+     PostgresDsn,
      computed_field,
      model_validator,
  )
```

Zamijeniti MySQL blok s PostgreSQL blokom:

```diff
-     MYSQL_SERVER: str = "localhost"
-     MYSQL_PORT: int = 3306
-     MYSQL_USER: str = "root"
-     MYSQL_PASSWORD: str = ""
-     MYSQL_DB: str = "fastapi_app"
-
-     @computed_field
-     @property
-     def SQLALCHEMY_DATABASE_URI(self) -> str:
-         return (
-             f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
-             f"@{self.MYSQL_SERVER}:{self.MYSQL_PORT}/{self.MYSQL_DB}"
-         )
+     POSTGRES_SERVER: str
+     POSTGRES_PORT: int = 5432
+     POSTGRES_USER: str
+     POSTGRES_PASSWORD: str = ""
+     POSTGRES_DB: str = ""
+
+     @computed_field
+     @property
+     def SQLALCHEMY_DATABASE_URI(self) -> PostgresDsn:
+         return PostgresDsn.build(
+             scheme="postgresql+psycopg",
+             username=self.POSTGRES_USER,
+             password=self.POSTGRES_PASSWORD,
+             host=self.POSTGRES_SERVER,
+             port=self.POSTGRES_PORT,
+             path=self.POSTGRES_DB,
+         )
```

Vratiti provjeru u `_enforce_non_default_secrets`:

```diff
+ self._check_default_secret("POSTGRES_PASSWORD", self.POSTGRES_PASSWORD)
  self._check_default_secret(
```

---

### 3. `backend/app/models.py`

Ukloniti `import sqlalchemy as sa` i cijelu `UUIDType` klasu (prvih ~20 redova nakon importa).

Vratiti čiste UUID fieldove bez `sa_type`:

```diff
  class User(UserBase, table=True):
-     id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True, sa_type=UUIDType())
+     id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
```

```diff
  class Item(ItemBase, table=True):
-     id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True, sa_type=UUIDType())
+     id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
      ...
-     owner_id: uuid.UUID = Field(foreign_key="user.id", nullable=False, ondelete="CASCADE", sa_type=UUIDType())
+     owner_id: uuid.UUID = Field(foreign_key="user.id", nullable=False, ondelete="CASCADE")
```

---

### 4. Alembic migracija `d98dd8ec85a3` — UUID

Zamijeniti cijeli sadržaj `upgrade()` s originalnom PostgreSQL verzijom:

```python
from sqlalchemy.dialects import postgresql

def upgrade():
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')

    op.add_column('user', sa.Column('new_id', postgresql.UUID(as_uuid=True), default=sa.text('uuid_generate_v4()')))
    op.add_column('item', sa.Column('new_id', postgresql.UUID(as_uuid=True), default=sa.text('uuid_generate_v4()')))
    op.add_column('item', sa.Column('new_owner_id', postgresql.UUID(as_uuid=True), nullable=True))

    op.execute('UPDATE "user" SET new_id = uuid_generate_v4()')
    op.execute('UPDATE item SET new_id = uuid_generate_v4()')
    op.execute('UPDATE item SET new_owner_id = (SELECT new_id FROM "user" WHERE "user".id = item.owner_id)')

    op.alter_column('user', 'new_id', nullable=False)
    op.alter_column('item', 'new_id', nullable=False)

    op.drop_constraint('item_owner_id_fkey', 'item', type_='foreignkey')
    op.drop_column('item', 'owner_id')
    op.alter_column('item', 'new_owner_id', new_column_name='owner_id')

    op.drop_column('user', 'id')
    op.alter_column('user', 'new_id', new_column_name='id')
    op.drop_column('item', 'id')
    op.alter_column('item', 'new_id', new_column_name='id')

    op.create_primary_key('user_pkey', 'user', ['id'])
    op.create_primary_key('item_pkey', 'item', ['id'])
    op.create_foreign_key('item_owner_id_fkey', 'item', 'user', ['owner_id'], ['id'])
```

---

### 5. Alembic migracija `1a31ce608336` — cascade delete

```diff
  def upgrade():
      op.alter_column('item', 'owner_id',
-                existing_type=sa.String(36),
+                existing_type=sa.UUID(),
                 nullable=False)

  def downgrade():
      op.alter_column('item', 'owner_id',
-                existing_type=sa.String(36),
+                existing_type=sa.UUID(),
                 nullable=True)
```

---

### 6. `.env`

```diff
- MYSQL_SERVER=localhost
- MYSQL_PORT=3306
- MYSQL_USER=root
- MYSQL_PASSWORD=
- MYSQL_DB=fastapi_app
+ POSTGRES_SERVER=localhost
+ POSTGRES_PORT=5432
+ POSTGRES_USER=postgres
+ POSTGRES_PASSWORD=tvoja_lozinka
+ POSTGRES_DB=fastapi_app
```

---

## Baza podataka

PostgreSQL je već pokrenut u Laragonu na portu 5432.

```powershell
# Pronaći psql.exe u Laragonu
$psql = Get-ChildItem "C:\laragon\bin\pgsql" -Recurse -Filter "psql.exe" | Select-Object -First 1 -ExpandProperty FullName

# Kreirati bazu
& $psql -U postgres -c "CREATE DATABASE fastapi_app;"

# Instalirati dependencije (psycopg umjesto pymysql)
$env:Path = "$env:USERPROFILE\.local\bin;" + $env:Path
uv sync --directory backend

# Pokrenuti migracije (svježa baza, sve od početka)
cd backend
uv run alembic upgrade head
```

---

## Zašto je MySQL zahtijevao više posla

| Problem | MySQL | PostgreSQL |
|---|---|---|
| UUID tip | Nema native UUID — treba VARCHAR(36) + custom TypeDecorator | Native UUID tip, radi out-of-the-box |
| UUID generiranje | `UUID()` funkcija | `uuid_generate_v4()` via `uuid-ossp` extension |
| SQLAlchemy UUID | Treba custom `UUIDType` (20-ak redova koda) | Nativna podrška, nula prilagodbi |
| Alembic migracije | 2 migracije ručno repisane | Originalne rade bez izmjena |
| Identifier quoting | Backtick `` `user` `` | Double quote `"user"` |
| FK constraint nazivi | MySQL generira vlastite (`item_ibfk_1`) | Čuvaju se definirani nazivi |

**PostgreSQL je first-class citizen za SQLAlchemy i SQLModel** — originalni template radi bez ijedne prilagodbe.
