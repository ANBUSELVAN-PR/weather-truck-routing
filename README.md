# Weather-Aware Truck Routing

Weather-aware route planning for US and Canadian truck trips. The app compares TomTom truck routes, classifies hourly checkpoint risk, ranks routes, and renders a 49-hour corridor heatmap.

## Architecture

```mermaid
flowchart LR
  UI[React + TypeScript] -->|POST /api/plan| API[Django REST API]
  API -->|Truck routes and geocoding| TomTom[TomTom APIs]
  API -->|Hourly coordinates| Weather[Open-Meteo]
  UI -->|Vector basemap| FreeMap[OpenFreeMap]
```

- Backend: Django 5.2, Django REST Framework, httpx, no database.
- Frontend: React, strict TypeScript, Vite, MapLibre GL, lazy-loaded map bundle.
- Routing/geocoding: TomTom backend-only API key.
- Weather: Open-Meteo, no key, 30-minute in-process cache.
- Hosting target: two Vercel projects with `/api/*` rewriting to the backend.

## Local setup

Backend:

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
# Set TOMTOM_API_KEY in .env
.venv/bin/python manage.py runserver
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The Vite dev server proxies `/api` to `127.0.0.1:8000`.

## Commands

```bash
# Backend
cd backend
.venv/bin/pytest -q
.venv/bin/ruff check config planner
.venv/bin/python manage.py check

# Frontend
cd frontend
npm test -- --run
npm run lint
npm run typecheck
npm run build
```

## API

`POST /api/plan` accepts `origin`, `destination`, `departureTime` as an ISO 8601 offset, `loadWeightLb` from 1 to 80,000, and `intervalMiles` 10, 25, or 50. `GET /api/health` returns service health.

## Risk, ETA, ranking, and heatmap

Checkpoint risk uses the maximum of wind, rain, and snowfall rules, including gross-load wind overrides. Covered miles use midpoint Voronoi segments around checkpoints. Ranking compares no-travel miles, severe miles, high miles, mile-weighted average risk, and duration after rounding. TomTom progress points provide ETA interpolation rather than constant-speed estimates.

The heatmap covers route corridors within about 25 miles, adapts a grid to a roughly 300-cell cap, and stores 49 hourly integer-risk frames starting at departure hour.

## Assumptions and limitations

- The 35,000 lb empty-rig assumption is added to the payload weight for TomTom gross vehicle weight.
- Current app horizon is constrained to the 48-hour period requested by the product contract.
- Missing weather fields fail the plan instead of being treated as Low.
- Open-Meteo data is subject to its free non-commercial terms and shared-hosting rate limits.
- TomTom and weather services are external; a key or outage can prevent planning.
