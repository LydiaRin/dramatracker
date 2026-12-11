# DramaTracker frontend

The web interface for DramaTracker, built with React 19, TypeScript, Vite and React Router.

## Run

Start the [backend](../backend/README.md) first, then from `frontend/`:

```bash
npm install
npm run dev
```

Open http://localhost:5173. The backend only accepts requests from that address, so if Vite picks another port, free 5173 and restart.

| Command | Purpose |
| --- | --- |
| `npm run dev` | Development server with hot reload |
| `npm run build` | Type-check and build into `dist/` |
| `npm run lint` | Run ESLint |
| `npm run preview` | Serve the built app (on another port, so add it to the backend's CORS list first) |

The API is expected at `http://localhost:8000`. To change that, create `frontend/.env.local`:

```ini
VITE_API_URL=http://localhost:9000
```

## Pages

| URL | File | What it does |
| --- | --- | --- |
| `/` | `Home.tsx` | Tonight's drama, recommendations, queue and next renewal |
| `/discover` | `Discover.tsx` | The swipe deck and mood steering |
| `/watchlist` | `Watchlist.tsx` | Dramas you're watching, have queued or finished |
| `/drama/:id` | `DramaPage.tsx` | One drama: details, progress and AI questions |
| `/subscriptions` | `Subscriptions.tsx` | Streaming subscriptions and renewal dates |

Two links can carry a setting: `/discover?mood=<text>` opens the deck steered to a mood, and `/watchlist?tab=watching|planned|done` opens a tab.

## Structure

```
src/
  main.tsx       entry point
  App.tsx        routes
  api.ts         every backend call, and the types they return
  accent.ts      per-drama colours and Chinese numerals
  moods.ts       the preset moods
  index.css      theme variables and base styles
  App.css        shared styles
  pages/         one component per page, some with their own CSS
  components/    Layout, SearchBox, Poster, DramaCard
```

`HeroArt.tsx` is an ink-wash illustration that isn't currently used.

## Conventions

- **API calls:** always go through `api` in `api.ts`. Its types mirror the backend's `schemas.py`, so update both together.
- **State:** each page loads its own data with React hooks. There is no global store.
- **AI calls:** `setDirection`, `ask` and `reason` can take 10–30 seconds on CPU, so show a loading state.

## Styling

The theme is "Cinema Noir": near-black, with one strong colour per drama. It's plain CSS, and the theme colours and fonts are variables at the top of `index.css`.

The backend picks each drama's colour from its poster. To apply it, put `accentStyle` on a wrapper and use the variables inside:

```tsx
<section style={accentStyle(drama.accent)}>
```

```css
.button { background: var(--accent); color: var(--on-accent); }
```

`--on-accent` is a text colour that stays readable on the accent. Dramas without a colour fall back to red.
