# Development Setup

## Backend

Create a Python environment, then install dependencies:

```powershell
cd backend
python -m pip install -r requirements.txt
```

LensRate is PostgreSQL-first. Configure:

```powershell
$env:POSTGRES_DB="lensrate"
$env:POSTGRES_USER="lensrate"
$env:POSTGRES_PASSWORD="lensrate"
$env:POSTGRES_HOST="localhost"
$env:POSTGRES_PORT="5432"
```

For local schema/tests without PostgreSQL, use the explicit SQLite fallback:

```powershell
$env:LENSRATE_SQLITE="1"
```

Run migrations and seed the platform:

```powershell
python manage.py migrate
python manage.py import_seed_sources
python manage.py import_seed_lenses
python manage.py build_seed_features
python manage.py recompute_scores
python manage.py audit_seed_sources
python manage.py runserver 8000
```

`audit_seed_sources` is a no-network, SourcePolicyGate-backed source readiness pass. It creates `CrawlJob` and `CrawlLog` rows for each registered seed source and blocks draft/high-risk community sources until a reviewed policy exists.

Open Django Admin at `http://localhost:8000/admin/`.

## Frontend

```powershell
cd frontend
npm install
npm run dev
```

The frontend runs at `http://localhost:4000` and reads `http://localhost:8000/api` by default.

Override the API base URL:

```powershell
$env:VITE_API_BASE_URL="http://localhost:8000/api"
npm run dev
```

## Verification

```powershell
cd backend
$env:LENSRATE_SQLITE="1"
python manage.py test
python manage.py check
```

Frontend:

```powershell
cd frontend
npm run build
```
