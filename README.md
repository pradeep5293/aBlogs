# Influence OS - LinkedIn Personal Branding AI Agent

## Backend (FastAPI)

Prerequisites: Python 3.11+, optionally Docker.

### Local Setup

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# Create .env (optional) with OPENAI_API_KEY, DATABASE_URL, etc.
cp .env.example .env 2>/dev/null || true
python - <<'PY'
from app.database import Base, engine
Base.metadata.create_all(bind=engine)
print('DB initialized')
PY
./uvicorn_app.sh
```

API will be available at http://localhost:8000

### Docker

```bash
cd backend
docker build -t influence-os-backend .
docker run --rm -p 8000:8000 --env-file .env influence-os-backend
```

### Key Endpoints
- GET /api/health
- POST /api/users
- GET /api/users/{id}
- POST /api/posts?user_id={id}
- GET /api/posts?user_id={id}
- PATCH /api/posts/{post_id}
- POST /api/content/generate?user_id={id}
- POST /api/content/ideas?user_id={id}
- GET /api/content/ideas?user_id={id}

## Notes
- Default DB is SQLite (`data.db`). Set `DATABASE_URL` for Postgres in `.env`.
- Set `OPENAI_API_KEY` to enable AI content generation.