# DramaTracker backend

The FastAPI service behind DramaTracker. It stores the drama catalog and watchlist in PostgreSQL, fetches drama data from TMDB, and uses local Ollama models for recommendations and Q&A.

For first-time installation, including the database and `.env`, follow the [main README](../README.md#setup). It also lists the [API endpoints](../README.md#api) and [maintenance scripts](../README.md#maintenance-scripts).

## Run

PostgreSQL must be running. From `backend/`:

```bash
source .venv/bin/activate
alembic upgrade head
uvicorn main:app --reload
```

The API is at http://localhost:8000, with interactive docs at http://localhost:8000/docs.

Run `uvicorn`, `alembic` and the scripts from this folder: imports such as `from store.db import ...` are relative to it.

## Structure

A request passes through these layers:

```
routers/  →  controllers/  →  services/  →  TMDB, Ollama
                   ↓              ↓
                 store/  →  PostgreSQL
```

| Path | Role |
| --- | --- |
| `main.py` | Creates the app, sets CORS, registers routers |
| `routers/` | URLs, parameters and response types |
| `controllers/` | Application logic and database queries |
| `services/catalog.py` | Saves TMDB dramas and their streaming platforms |
| `services/tmdb.py` | TMDB client |
| `services/llm.py` | Ollama client: embeddings and text |
| `services/accent.py` | Picks a drama's accent colour from its poster |
| `store/models.py` | Database tables |
| `store/db.py` | Engine and sessions |
| `schemas.py` | Request and response shapes |
| `dependencies.py` | `CURRENT_USER_ID`, the single hard-coded user |
| `scripts/` | Seeding and backfills |

`store/user.py` is an unused draft of login support. It needs `bcrypt`, which isn't in `requirements.txt`.

## Database

| Table | Contents |
| --- | --- |
| `dramas` | The catalog, including each synopsis embedding and cached AI reason |
| `users` | The user and their current mood for the deck |
| `watchlist_entries` | Status, current episode, platform and rewatch flag |
| `dismissed_dramas` | Dramas marked "not for me" |
| `platforms` | Streaming services |
| `drama_platforms` | Where each drama is available, by region |
| `subscriptions` | The user's tier and renewal date per platform |

Watchlist statuses are `watching`, `planned` and `done`. The API doesn't validate them.

To change the schema, edit `store/models.py`, then:

```bash
alembic revision --autogenerate -m "describe the change"
# review the new file in migrations/versions/
alembic upgrade head
```

Commit the migration together with the model change.

## Things to know

- **Two kinds of id:** `POST /dramas/{tmdb_id}` and `POST /watchlist/{tmdb_id}` take TMDB ids. Other drama routes take our own `drama_id`, and watchlist updates take `entry_id`.
- **Route order matters:** in `routers/discover.py`, `/direction` must stay above `/{drama_id}`, or "direction" is read as an id.
- **Catalog data isn't refreshed automatically:** existing dramas are returned as saved. Re-running the seed updates those it finds on TMDB.
- **"Top rated" is id order:** the seed inserts the best-rated dramas first, so dramas added later rank last.
- **Changing the embedding model:** the vector columns have 1,024 dimensions, to match `bge-m3`. A new model means re-embedding every drama, and a migration if its size differs.

## Troubleshooting

| Problem | Likely cause |
| --- | --- |
| `KeyError: 'DATABASE_URL'` or `'TMDB_API_KEY'` | `backend/.env` is missing or incomplete |
| 401 from TMDB | `TMDB_API_KEY` holds the short API key instead of the Read Access Token |
| 503 "The local AI is not reachable" | Ollama is off, a model isn't pulled, or the reply timed out |
| 404 "User not found", or a foreign key error on `user_id` | There is no user with id 1 ([setup step 2](../README.md#2-backend)) |
| New dramas never rank well in the deck | Ollama was off when they were saved: run `python -m scripts.embed` |
| CORS error in the browser | The frontend isn't on `http://localhost:5173`, the only origin allowed in `main.py` |
