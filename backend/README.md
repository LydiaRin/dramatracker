# DramaTracker 追剧
 
A personal app for choosing and tracking Chinese dramas. Swipe through a deck of recommendations, keep your place in what you're watching, and see when your streaming subscriptions renew.
 
Recommendations and drama Q&A use AI models that run on your own machine through [Ollama](https://ollama.com). Drama data comes from [TMDB](https://www.themoviedb.org).
 
## Features
 
- **Discover deck:** sort dramas with a swipe or the arrow keys: not for me (←), want to watch (→), already watched (↓), would rewatch (↑). The deck learns from your answers.
- **Mood steering:** describe what you feel like watching ("something light, no tragedy") and the deck adjusts.
- **Ask about a drama:** get a short reason you might like it, or ask a question, answered from the synopsis without spoilers.
- **Watchlist:** track status, current episode and platform.
- **Search:** looks in the local catalog first, then on TMDB.
- **Subscriptions:** record each platform's tier and renewal date.
 
## Stack
 
| Part | Built with |
| --- | --- |
| Frontend | React 19, TypeScript, Vite |
| Backend | FastAPI, SQLAlchemy, Alembic |
| Database | PostgreSQL with pgvector |
| Local AI | Ollama: `bge-m3` (embeddings), `qwen2.5:7b` (text) |
| Containers | Docker Compose (backend + PostgreSQL) |
 
## Run with Docker
 
The quickest way to run the backend. Docker Compose starts the API and a PostgreSQL database with pgvector, so you don't need Python or PostgreSQL installed. You still need Docker, Node.js for the frontend, Ollama for the AI features, and a TMDB account.
 
### 1. Secrets
 
Create `backend/.env` with your TMDB token (see [Setup](#2-backend) for which token):
 
```ini
TMDB_API_KEY=your_tmdb_read_access_token
```
 
Compose sets `DATABASE_URL` itself, so leave it out or keep your local value: the container ignores it.
 
### 2. Ollama
 
Pull the models and let Ollama accept connections from the container:
 
```bash
ollama pull bge-m3
ollama pull qwen2.5:7b
sudo mkdir -p /etc/systemd/system/ollama.service.d
printf '[Service]\nEnvironment="OLLAMA_HOST=0.0.0.0"\n' | sudo tee /etc/systemd/system/ollama.service.d/override.conf
sudo systemctl daemon-reload && sudo systemctl restart ollama
```
 
`0.0.0.0` makes Ollama reachable from your local network too. Remove the override file when you aren't using Docker.
 
### 3. Start the backend
 
From the repository root:
 
```bash
docker compose up --build
```
 
Migrations run each time the backend starts. The API is at http://localhost:8000. The database is published on port 5433, so it doesn't clash with a local PostgreSQL on 5432.
 
### 4. First run only: user and catalog
 
The database starts empty. In a second terminal, add the user and fill the catalog:
 
```bash
docker compose exec db psql -U postgres -d dramatracker -c "INSERT INTO users (id, email) VALUES (1, 'you@example.com');"
docker compose exec backend python -m scripts.seed
```
 
To reuse an existing local database instead of seeding, restore a dump into the container:
 
```bash
pg_dump -Fc dramatracker > dramatracker.dump
docker compose up -d db
docker compose exec -T db pg_restore -U postgres -d dramatracker --no-owner < dramatracker.dump
```
 
### 5. Frontend
 
```bash
cd frontend
npm install
npm run dev
```
 
Open http://localhost:5173.
 
### Stop
 
`docker compose down` stops the containers and keeps the data. `docker compose down -v` also deletes the database volume.
 
## Setup
 
To run everything without Docker, you need Python, Node.js, PostgreSQL with the [pgvector](https://github.com/pgvector/pgvector) extension, Ollama, and a TMDB account.
 
### 1. Database and AI models
 
```bash
createdb dramatracker
ollama pull bge-m3
ollama pull qwen2.5:7b
```
 
The first migration that uses pgvector runs `CREATE EXTENSION vector`. If your database user isn't allowed to do that, run it once as a superuser.
 
### 2. Backend
 
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
 
Create `backend/.env`:
 
```ini
DATABASE_URL=postgresql+psycopg://USER:PASSWORD@localhost:5432/dramatracker
TMDB_API_KEY=your_tmdb_read_access_token
```
 
`TMDB_API_KEY` must be the **API Read Access Token** from your TMDB settings, not the shorter API key.
 
Create the tables, then add the single user the app runs as (it must have id 1):
 
```bash
alembic upgrade head
psql dramatracker -c "INSERT INTO users (id, email) VALUES (1, 'you@example.com');"
```
 
With Ollama running, fill the catalog. This fetches up to 2,000 top-rated dramas, so it takes a while:
 
```bash
python -m scripts.seed
```
 
Start the API:
 
```bash
uvicorn main:app --reload
```
 
It runs at http://localhost:8000, with interactive docs at http://localhost:8000/docs.
 
### 3. Frontend
 
In a second terminal:
 
```bash
cd frontend
npm install
npm run dev
```
 
Open http://localhost:5173. The backend only accepts browser requests from that address. To use an API at another URL, set `VITE_API_URL`.
 
## How recommendations work
 
1. Each drama's title, genres and synopsis become an embedding, stored in PostgreSQL.
2. Your taste is the average of the dramas on your list. Rewatches count double, and dismissed dramas push it away.
3. If you typed a mood, `qwen2.5:7b` first rewrites it as a positive description, because embeddings don't understand "no tragedy". That description then gets 60% of the weight.
4. The deck shows the dramas closest to the result. With no list and no mood, it shows top-rated dramas instead.
 
The weights are at the top of [discover_controller.py](backend/controllers/discover_controller.py).
 
## API
 
| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Health check |
| `GET /discover` | The deck (`limit`, `order=for_you\|top`) |
| `POST /discover/{drama_id}` | Classify a drama: `want`, `no`, `watched` or `rewatch` |
| `DELETE /discover/{drama_id}` | Undo a "no" |
| `GET`, `PUT`, `DELETE /discover/direction` | Read, set or clear the mood |
| `POST /discover/{drama_id}/ask` | Ask a question about a drama |
| `GET /discover/{drama_id}/reason` | Why you might like it |
| `GET /dramas/search?q=` | Search the catalog, then TMDB |
| `GET /dramas/{drama_id}` | One drama |
| `POST /dramas/{tmdb_id}` | Add a TMDB drama to the catalog |
| `GET /watchlist` | Your list |
| `POST /watchlist/{tmdb_id}` | Add a drama to your list |
| `PATCH`, `DELETE /watchlist/{entry_id}` | Update or remove an entry |
| `GET /platforms` | Known platforms |
| `GET /subscriptions` | Your subscriptions |
| `PUT /subscriptions/{platform_id}` | Add or update a subscription |
 
## Maintenance scripts
 
Run from `backend/` with the virtual environment active.
 
| Command | Purpose |
| --- | --- |
| `python -m scripts.seed` | Fill the catalog from TMDB |
| `python -m scripts.embed` | Add missing embeddings, for example if Ollama was off during seeding |
| `python -m scripts.backfill` | Re-fetch dramas that have no synopsis |
| `python -m scripts.backfill_art` | Add missing backdrops and accent colours |
 
## Tests
 
The API tests run against a live backend with a seeded catalog, and the AI tests also need Ollama:
 
```bash
cd api-tests
npm test
```
 
They use your real database and are written to clean up after themselves.
 
## Project layout
 
```
backend/
  routers/       HTTP endpoints
  controllers/   application logic
  services/      TMDB, Ollama, catalog sync, poster colours
  store/         database models and session
  migrations/    Alembic migrations
  scripts/       seeding and backfills
  Dockerfile     backend image
frontend/src/
  pages/         one file per screen
  components/    shared UI
  api.ts         every call to the backend
api-tests/       API tests
docker-compose.yml  backend + PostgreSQL containers
```
 
## Limitations
 
- Single user, with no login: don't expose the API publicly.
- Streaming availability is synced for the US only.
- AI answers can take 10–30 seconds on CPU.
 
