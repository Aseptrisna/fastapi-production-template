# FastAPI Production-Ready Template

Starter template FastAPI dengan arsitektur **modular monolith berbasis domain**, siap pakai untuk project kecil hingga besar.

## Tech Stack

| Layer | Technology |
|---|---|
| Framework | FastAPI + Uvicorn |
| ORM | SQLAlchemy 2.0 (async) |
| Migration | Alembic |
| Database | PostgreSQL |
| Cache | Redis (opsional, graceful fallback) |
| Auth | JWT (access + refresh token) + bcrypt |
| Config | pydantic-settings (`.env`) |
| Testing | pytest + httpx + aiosqlite |
| Linting | Ruff (lint + format + isort) |
| CI/CD | GitHub Actions |
| Container | Docker multi-stage + Compose |

## Fitur Bawaan

- **JWT Auth lengkap** — register, login, refresh token, RBAC (`require_role`)
- **Generic Base Repository** — CRUD otomatis, tinggal extend per domain
- **TimestampMixin** — `created_at` + `updated_at` otomatis
- **Event Bus** — domain decoupling via in-process event system
- **Redis Cache** — get/set/delete + pattern delete, fallback no-op jika Redis mati
- **Rate Limiter** — per-IP, Redis-backed (fallback in-memory)
- **Standar Response** — format konsisten untuk semua endpoint
- **Central Error Handling** — AppException → JSON response
- **Structured Logging** — `timestamp | level | request_id | logger | message`
- **Request ID** — auto-propagate via `X-Request-ID` header
- **CORS** — configurable via `.env`
- **Health Check** — `GET /health` dengan version & environment info
- **Versioned API** — semua domain di bawah `/api/v1`
- **Test Isolation** — SQLite in-memory, dependency override, factory pattern
- **CI Pipeline** — lint + test otomatis di GitHub Actions

## Struktur Folder

```
app/
├── main.py                          # Entrypoint, lifespan, middleware, error handlers
├── core/
│   ├── config.py                    # pydantic-settings (load .env)
│   ├── db.py                        # Engine, session, Base, TimestampMixin
│   ├── logging.py                   # Structured logging + request_id
│   ├── security.py                  # JWT encode/decode, password hash/verify
│   ├── cache.py                     # Redis cache (graceful fallback)
│   └── events.py                    # In-process event bus
├── common/
│   ├── exceptions.py                # AppException, NotFoundException, dll
│   ├── responses.py                 # success_response(), error_response()
│   ├── pagination.py                # PaginationParams + MetaData
│   ├── base_repository.py           # Generic CRUD repository
│   └── middleware/
│       └── rate_limit.py            # Rate limiting middleware
├── api/
│   └── v1/
│       ├── router.py                # Aggregator semua domain routers
│       └── deps.py                  # get_current_user, require_role, get_db
└── domains/
    ├── auth/                        # Auth domain (JWT + RBAC)
    │   ├── models.py                # User model (UUID, role, is_active)
    │   ├── schemas.py               # Register, Login, Refresh, UserRead
    │   ├── repository.py            # UserRepository (extends BaseRepository)
    │   ├── service.py               # AuthService
    │   └── router.py                # /auth/register, /login, /refresh, /me
    └── activities/                   # Domain contoh
        ├── models.py                # Activity model (UUID + timestamps)
        ├── schemas.py               # ActivityCreate, ActivityUpdate, ActivityRead
        ├── repository.py            # ActivityRepository (extends BaseRepository)
        ├── service.py               # ActivityService (with event emission)
        └── router.py                # Full CRUD endpoints

tests/
├── conftest.py                      # SQLite in-memory, session override, client fixture
├── factories.py                     # make_activity(), make_user()
├── test_health.py                   # Health check tests
└── domains/
    └── test_activities.py           # Full CRUD test suite

alembic/                             # Async Alembic migrations
.github/workflows/ci.yml            # Lint + test pipeline
```

## Quick Start

### Setup Lokal

```bash
# 1. Clone
git clone <repo-url> && cd fast-api-template

# 2. Virtual environment
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
.venv\Scripts\activate      # Windows

# 3. Install
pip install -e ".[dev]"

# 4. Environment
cp .env.example .env
# Edit .env sesuai kebutuhan

# 5. Database
docker compose up postgres redis -d

# 6. Migration
alembic revision --autogenerate -m "initial"
alembic upgrade head

# 7. Run
uvicorn app.main:app --reload
```

Buka http://localhost:8000/docs untuk Swagger UI.

### Docker Compose (Full Stack)

```bash
cp .env.example .env
docker compose up --build
```

### Run Tests

```bash
pytest -v
```

Tests berjalan di SQLite in-memory — tidak perlu PostgreSQL/Redis.

## API Endpoints

### Health
| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |

### Auth (`/api/v1/auth`)
| Method | Path | Description |
|---|---|---|
| POST | `/auth/register` | Register user baru |
| POST | `/auth/login` | Login, return access + refresh token |
| POST | `/auth/refresh` | Refresh token pair |
| GET | `/auth/me` | Get current user (requires auth) |

### Activities (`/api/v1/activities`)
| Method | Path | Description |
|---|---|---|
| GET | `/activities` | List (paginated) |
| GET | `/activities/{id}` | Get by ID |
| POST | `/activities` | Create |
| PATCH | `/activities/{id}` | Partial update |
| DELETE | `/activities/{id}` | Delete |

## Standar Response Format

**Sukses:**
```json
{
  "success": true,
  "code": "SUCCESS",
  "message": "Request processed successfully",
  "data": { "id": "...", "name": "..." },
  "meta": { "page": 1, "per_page": 20, "total": 50, "total_pages": 3 },
  "error": null
}
```

**Error:**
```json
{
  "success": false,
  "code": "NOT_FOUND",
  "message": "Activity not found",
  "data": null,
  "meta": null,
  "error": { "details": "..." }
}
```

Kode standar: `SUCCESS`, `CREATED`, `NOT_FOUND`, `BAD_REQUEST`, `UNAUTHORIZED`, `FORBIDDEN`, `VALIDATION_ERROR`, `RATE_LIMITED`, `CONFLICT`, `INTERNAL_ERROR`

## Cara Menambah Domain Baru

Contoh: menambah domain **`projects`**.

### 1. Buat folder

```
app/domains/projects/
├── __init__.py
├── models.py
├── schemas.py
├── repository.py
├── service.py
└── router.py
```

### 2. Model — inherit `TimestampMixin` + `Base`

```python
# app/domains/projects/models.py
import uuid
from sqlalchemy import String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.core.db import Base, TimestampMixin

class Project(TimestampMixin, Base):
    __tablename__ = "projects"
    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
```

### 3. Repository — extend `BaseRepository` (CRUD gratis)

```python
# app/domains/projects/repository.py
from sqlalchemy.ext.asyncio import AsyncSession
from app.common.base_repository import BaseRepository
from app.domains.projects.models import Project

class ProjectRepository(BaseRepository[Project]):
    def __init__(self, session: AsyncSession):
        super().__init__(Project, session)

    # Tambah query spesifik domain di sini
```

### 4. Schemas, Service, Router (ikuti pola `activities`)

### 5. Daftarkan (3 titik sentuh)

```python
# app/api/v1/router.py — tambah 2 baris:
from app.domains.projects.router import router as projects_router
api_v1_router.include_router(projects_router)

# alembic/env.py — tambah 1 baris:
from app.domains.projects.models import Project  # noqa: F401
```

### 6. Migration

```bash
alembic revision --autogenerate -m "add projects table"
alembic upgrade head
```

## Protected Endpoint & RBAC

```python
from app.api.v1.deps import get_current_user, require_role

# Endpoint yang butuh login (role apapun):
@router.get("/secret")
async def secret(user: dict = Depends(get_current_user)):
    return success_response(data={"user": user["sub"]})

# Endpoint khusus admin:
@router.delete("/users/{id}", dependencies=[Depends(require_role("admin"))])
async def delete_user(...):
    ...
```

## Event System

```python
from app.core.events import event_bus

# Subscribe (di domain lain atau di main.py)
@event_bus.on("activity.created")
async def notify_on_activity(data: dict):
    print(f"New activity: {data['name']}")

# Emit (dari service)
await event_bus.emit("activity.created", {"id": "...", "name": "..."})
```

## Caching

```python
from app.core.cache import cache_get, cache_set, cache_delete

# Di service layer
cached = await cache_get("activities:list:page1")
if not cached:
    data = await repo.get_all(...)
    await cache_set("activities:list:page1", data, ttl=300)
```

## Database Migration

```bash
alembic revision --autogenerate -m "deskripsi perubahan"
alembic upgrade head        # apply
alembic downgrade -1        # rollback satu step
alembic history             # lihat history
```

## Code Quality

```bash
pre-commit install          # setup hooks
ruff check . --fix          # lint
ruff format .               # format
```
