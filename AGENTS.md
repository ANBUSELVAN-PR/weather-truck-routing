# Repository Conventions

- Monorepo: `backend/` Django REST, `frontend/` React + TypeScript + Vite.
- Backend domain code in `backend/planner/domain/` must be pure and I/O-free.
- Use strict TypeScript and plain CSS modules in the frontend.
- Never commit `.env` files or API keys.
- Run backend tests/lint with `.venv/bin/pytest -q` and `.venv/bin/ruff check backend`.
- Run frontend tests/lint/build with `npm test -- --run`, `npm run lint`, `npm run typecheck`, and `npm run build` from `frontend/`.

## Risk levels

Use integer levels: Low=0, Moderate=1, High=2, Severe=3, NoTravel=4.
Checkpoint level is the maximum of wind, rain, and snow levels after load overrides.

## Ranking

Sort ascending by rounded no-travel miles, severe miles, high miles, average risk, and duration. Round miles to 0.1 and average risk to 0.01 before comparing.
