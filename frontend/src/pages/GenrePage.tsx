import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, errorText } from '../api'
import type { Drama } from '../api'
import DramaCard from '../components/DramaCard'
import { GENRES, GENRE_ZH } from '../genres'
import './GenrePage.css'

// A plain list of every drama in one genre. The deck stays one click away for sorting them.
function GenrePage({ genre }: { genre: string }) {
  const [dramas, setDramas] = useState<Drama[]>([])
  const [loaded, setLoaded] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    api
      .byGenre(genre)
      .then(setDramas)
      .catch((e) => setError(errorText(e)))
      .finally(() => setLoaded(true))
  }, [genre])

  if (!(GENRES as readonly string[]).includes(genre)) {
    return (
      <div className="container genre-page">
        <p className="muted">No genre called “{genre}”.</p>
      </div>
    )
  }

  return (
    <div className="container genre-page">
      <div className="gp-head">
        <span className="brush gp-head-zh">{GENRE_ZH[genre]}</span>
        <div>
          <h1>{genre}</h1>
          {loaded && !error && (
            <p className="muted">
              {dramas.length} {dramas.length === 1 ? 'drama' : 'dramas'}
            </p>
          )}
        </div>
        {dramas.length > 0 && (
          <Link to={`/discover?genre=${encodeURIComponent(genre)}`} className="btn btn-accent gp-swipe">
            Sort these in the deck →
          </Link>
        )}
      </div>

      {/* Hop between genres without going back to Home */}
      <nav className="genre-filter gp-switch" aria-label="Genres">
        {GENRES.map((g) => (
          <Link key={g} to={`/genre/${encodeURIComponent(g)}`} className={g === genre ? 'genre-chip active' : 'genre-chip'}>
            <span className="genre-zh">{GENRE_ZH[g]}</span>
            {g}
          </Link>
        ))}
      </nav>

      {error && <p className="error">{error}</p>}
      {!loaded && <p className="muted">Loading…</p>}
      {loaded && !error && dramas.length === 0 && <p className="muted">No {genre} dramas in the catalog yet.</p>}
      <div className="grid">
        {dramas.map((d) => (
          <DramaCard key={d.id} drama={d} />
        ))}
      </div>
    </div>
  )
}

export default GenrePage
