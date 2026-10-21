# D.D.Vala ERP (DDV_ERP)

**سامانهٔ یکپارچهٔ مدیریت شرکت حمل و نقل — یک ERP دسکتاپ ماژولار با PySide6.**

A modular, RTL-first desktop ERP for freight forwarding and logistics: CRM, Shipment /
TMS inquiry & case management, Master Data, and 21 business modules (DG01–DG21) on top of
SQLAlchemy 2.0 + Alembic + Pydantic v2.

---

## Tech stack

| Layer | Technology |
|---|---|
| GUI | PySide6 6.6+ (Qt 6), RTL layout, Fusion style |
| Language | Python 3.12+ |
| ORM / DB | SQLAlchemy 2.0 (sync `psycopg2` + async `asyncpg`), PostgreSQL 16 |
| Migrations | Alembic 1.13+ (single source of truth for the schema) |
| Settings | Pydantic v2 + `pydantic-settings` (`.env` driven) |
| AI | `ollama` (local inference, `src/modules/ai_service.py`) |
| Tests | pytest 8+, pytest-cov |
| Lint / types | ruff 0.6+, mypy 1.11+ |

---

## Prerequisites

* **Python 3.12** (3.13 also supported)
* **PostgreSQL 16** running locally or reachable over TCP
* A PostgreSQL role that may create schemas (`public`, `masterdata`)

---

## Installation

```bash
# 1. virtual environment (Windows PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2. runtime dependencies
pip install -r requirements.txt

# 3. the project itself, in editable mode (includes the dev extra)
pip install -e ".[dev]"
```

> `requirements.txt` holds **runtime** dependencies only. `pytest`, `pytest-cov`, `ruff`
> and `mypy` live in the `dev` extra of `pyproject.toml`.

---

## Configuration

All runtime configuration is read from environment variables by the `config/` package.
Copy the template and edit it:

```bash
copy .env.example .env        # Windows
cp .env.example .env          # Linux / macOS
```

`.env.example` documents **every** variable that is actually read, grouped by prefix:

| Prefix | Owner module | Purpose |
|---|---|---|
| `DDV_ENV` | `config/environment.py` | runtime environment (`dev`/`test`/`stage`/`prod`) |
| `DDV_APP_*` | `config/application.py` | app name, debug flag, secret key, HTTP base URL |
| `DDV_DB_*` | `config/database.py` | PostgreSQL host/port/user/password/db + pool settings |
| `DDV_LOG_*` | `config/logging.py` | level, file/console targets, rotation, format |
| `DDV_SEC_*` | `config/security.py` | hashing/JWT algorithms, token lifetimes, allowed hosts |
| `DDV_FEATURE_*` | `config/features.py` | feature flags |
| `DDV_LOC_*` | `config/localization.py` | language, calendar, number locale |
| `DDV_PATH_*` | `config/paths.py` | path overrides |

`.env` is git-ignored — **never commit real credentials.**

> The DSN used by Alembic is injected at runtime from `config.database`
> (`alembic/env.py` → `config.set_main_option("sqlalchemy.url", ...)`), therefore
> `alembic.ini` intentionally contains **no** connection string.

---

## Database setup

Alembic is the only authority for the schema — `Base.metadata.create_all()` is never called
at runtime.

```bash
# create the database once
psql -U postgres -c "CREATE DATABASE ddvala_erp_dev;"

# apply every migration
alembic upgrade head

# check for ORM/schema drift (must report "No new upgrade operations detected")
alembic check
```

Optional seeders live in `scripts/`:

```bash
python scripts/seed_masterdata.py
python scripts/seed_operational_masterdata.py
```

---

## Running the application

```bash
# full application (main window, RTL)
python -m src
```

Equivalent: `python -m src.main`.

Run a single business module in isolation:

```bash
python run_dg.py --list       # list the available module codes
python run_dg.py DG01         # start module DG01 only
```

Other useful entry points:

```bash
python scripts/db_audit.py                              # verify Base / registry / metadata
python scripts/audit_codebase_contradictions.py         # static contradiction audit
python tools/project_exporter.py --list                 # export the project context
```

---

## Running the tests

```bash
pytest                      # whole suite (testpaths = ["tests"])
pytest -m unit              # only unit tests
pytest -m "integration"     # tests that need a database
pytest --collect-only       # collection check only (Gate 0 smoke test)
```

Pytest markers are declared in `pyproject.toml`: `unit`, `integration`, `slow`.

> `filterwarnings = ["error::DeprecationWarning"]` is enabled on purpose: deprecation
> warnings are treated as errors so that the code base cannot silently rot against
> newer PySide6 / SQLAlchemy releases.

---

## Linting and type checking

```bash
ruff check .                # lint
ruff format --check .       # formatting check
ruff format .               # apply formatting
mypy src                    # type check the application package
```

`pyproject.toml` holds the single source of truth for the tool configuration
(`[tool.ruff]`, `[tool.ruff.lint]`, `[tool.ruff.format]`, `[tool.mypy]`,
`[tool.pytest.ini_options]`, `[tool.coverage.run]`).

---

## Project structure

Snapshot generated from the live tree (virtualenvs, caches and `__pycache__` excluded):

```
DDV_ERP/
|-- .github/
|   `-- workflows/                # CI (ruff -> mypy -> pytest)
|-- alembic/                     # migration environment
|   |-- versions/                # revision scripts (single source of schema truth)
|   |-- env.py                   # injects the DSN from config.database
|   `-- script.py.mako
|-- config/                      # centralised configuration (no business logic)
|   |-- application.py           # DDV_APP_*
|   |-- database.py              # DDV_DB_*
|   |-- environment.py           # DDV_ENV
|   |-- features.py              # DDV_FEATURE_*
|   |-- localization.py          # DDV_LOC_*
|   |-- logging.py               # DDV_LOG_*
|   |-- paths.py                 # DDV_PATH_*
|   |-- security.py              # DDV_SEC_*
|   |-- settings.py              # aggregator
|   `-- version.py
|-- docs/                        # architecture & guideline documents (00 .. 12)
|-- scripts/                     # maintenance scripts (seeding, audits, inspection)
|-- src/
|   |-- core/                    # shared primitives: identifiers, enums, contracts
|   |-- domains/                 # pure domain logic (crm, shipment) - no ORM, no Qt
|   |-- infrastructure/          # persistence, repositories, analytics, external IO
|   |-- masterdata/              # master data domain (base, finance, geography, ...)
|   |-- modules/                 # DG01 .. DG21 business modules
|   |-- presentation/            # Qt views, styles, widgets, RTL helpers
|   |-- __main__.py              # `python -m src`
|   |-- main.py                  # application lifecycle
|   `-- module_runner.py         # single-module launcher
|-- tests/                       # pytest suite
|-- tools/                       # developer tooling (not an importable package)
|   `-- project_exporter.py
|-- .env.example                 # template for the environment variables
|-- alembic.ini                  # alembic configuration (no credentials!)
|-- pyproject.toml               # build, dependency, lint, type and test configuration
|-- requirements.txt             # pinned runtime dependencies
`-- run_dg.py                    # single-module launcher (CLI)
```

Layer dependency rule: `presentation -> modules -> domains -> core`, with `infrastructure`
implementing the ports declared by the domains. `config/` is a leaf and may be imported from
anywhere.

---

## Documentation

| # | Document | Content |
|---|---|---|
| 00 | [`docs/00_Project_Charter.md`](docs/00_Project_Charter.md) | project charter and scope |
| 01 | [`docs/01_System_Architecture.md`](docs/01_System_Architecture.md) | layers, components, runtime topology |
| 02 | [`docs/02_Coding_Standards.md`](docs/02_Coding_Standards.md) | coding conventions |
| 03 | [`docs/03_Naming_Convention.md`](docs/03_Naming_Convention.md) | naming rules |
| 04 | [`docs/04_Folder_Structure.md`](docs/04_Folder_Structure.md) | folder structure and placement rules |
| 05 | [`docs/05_Dependency_Rules.md`](docs/05_Dependency_Rules.md) | allowed import directions |
| 06 | [`docs/06_MasterData_Guideline.md`](docs/06_MasterData_Guideline.md) | master data rules |
| 07 | [`docs/07_Database_Guideline.md`](docs/07_Database_Guideline.md) | database and migration rules |
| 08 | [`docs/08_Domain_Guideline.md`](docs/08_Domain_Guideline.md) | domain layer rules |
| 09 | [`docs/09_Presentation_Guideline.md`](docs/09_Presentation_Guideline.md) | presentation layer rules |
| 10 | [`docs/10_Project_Roadmap.md`](docs/10_Project_Roadmap.md) | roadmap and phase status |
| 11 | [`docs/11_Remediation_Directive.md`](docs/11_Remediation_Directive.md) | governing remediation directive |
| 12 | [`docs/12_Operations_Runbook.md`](docs/12_Operations_Runbook.md) | operations runbook |

---

## License

Proprietary — D.D.Vala.
