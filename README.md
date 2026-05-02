# LensRate

LensRate is a Django + React platform for camera lens scoring and explanation. The current build focuses on official facts, support/firmware signals, professional-review summaries, low-frequency price snapshot placeholders, and traceable scoring.

It is not a crawler MVP, forum mirror, or comment-copying site.

## Current Status

- Django 5.x backend with PostgreSQL-first settings.
- Domain apps: `catalog`, `sources`, `pricing`, `scoring`, `ingestion`, `api`.
- SourcePolicyGate before seed/manual automated processing.
- Seed dataset for 16 lenses.
- Feature build and scoring v0 management commands.
- Read-only REST API.
- Vite + React dashboard for `localhost:4000`.

## Run Locally

Backend:

```powershell
cd backend
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py import_seed_sources
python manage.py import_seed_lenses
python manage.py build_seed_features
python manage.py recompute_scores
python manage.py runserver 8000
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:4000`.

## API

- `GET /api/lenses/`
- `GET /api/lenses/<id>/`
- `GET /api/lenses/<id>/features/`
- `GET /api/lenses/<id>/sources/`
- `GET /api/lenses/<id>/scores/`
- `GET /api/sources/`
- `GET /api/scores/leaderboard/`

## Limits

- No formal crawler in this round.
- No external batch scraping.
- No Xiaohongshu, Bilibili, Zhihu, Tieba, forum comments, app-private APIs, login-gated content, CAPTCHA bypass, or anti-bot bypass.
- No third-party full text, full review translations, video subtitles, danmaku, user comments, PII, or user images are stored.
- Reviews are used as filtered signals: metadata, citation links, and LensRate-authored summaries only.
- Public sources are prioritized. Non-public or semi-public sources stay blocked or manual-link-only until reviewed or authorized.
- If a rights holder objects to a citation, metadata record, or summary, the project should remove or correct it promptly and apologize where appropriate.
- Seed/manual values are labeled as seed/manual and should be replaced by approved extractors later.

## Next Steps

- Add official source extractors behind `SourcePolicyGate`.
- Add low-frequency price snapshot workers.
- Add professional review summary curation workflows.
- Expand scoring peer groups once source coverage is deeper.
