import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { api, errorText } from '../api'
import type { Drama } from '../api'
import DramaCard from '../components/DramaCard'
import { GENRES, GENRE_ZH, genreQuery, toggleGenre } from '../genres'
import './GenrePage.css'

// Browse the catalog by genre. Picking several shows the crossover (dramas that have all of them);
// the deck stays one click away for sorting them.
function GenrePage() {
  const [params, setParams] = useSearchParams()
  const picked = params.getAll('genre').filter((g) => (GENRES as readonly string[]).includes(g))
  const pickedKey = picked.join('|')

  // The answer remembers which pick it was for, so a new pick shows "Loading…" until its own answer arrives
  const [result, setResult] = useState<{ key: string; dramas: Drama[]; error: string | null } | null>(null)
  const loaded = result?.key === pickedKey
  const dramas = loaded ? result.dramas : []
  const error = loaded ? result.error : null

  useEffect(() => {
    if (picked.length === 0) return
    let current = true // a slower answer for an older pick must not overwrite a newer one
    api
      .byGenres(picked)
      .then((list) => current && setResult({ key: pickedKey, dramas: list, error: null }))
      .catch((e) => current && setResult({ key: pickedKey, dramas: [], error: errorText(e) }))
    return () => {
      current = false
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pickedKey])

  function pick(g: string) {
    setParams(new URLSearchParams(genreQuery(toggleGenre(picked, g))), { replace: true })
  }

  const title = picked.length ? picked.join(' + ') : 'Browse by genre'
  const zh = picked.length ? picked.map((g) => GENRE_ZH[g]).join(' · ') : '类型'

  return (
    <div className="container genre-page">
      <div className="gp-head">
        <span className="brush gp-head-zh">{zh}</span>
        <div>
          <h1>{title}</h1>
          {picked.length > 0 && loaded && !error && (
            <p className="muted">
              {dramas.length} {dramas.length === 1 ? 'drama' : 'dramas'}
            </p>
          )}
        </div>
        {picked.length > 0 && loaded && dramas.length > 0 && (
          <Link to={`/discover?${genreQuery(picked)}`} className="btn btn-accent gp-swipe">
            Sort these in the deck →
          </Link>
        )}
      </div>

      <p className="gp-hint muted">Pick several genres to see dramas that have all of them.</p>
      <div className="genre-filter gp-switch" role="group" aria-label="Genres">
        {picked.length > 0 && (
          <button type="button" className="genre-chip" onClick={() => setParams({}, { replace: true })}>
            Clear
          </button>
        )}
        {GENRES.map((g) => (
          <button
            key={g}
            type="button"
            className={picked.includes(g) ? 'genre-chip active' : 'genre-chip'}
            onClick={() => pick(g)}
            aria-pressed={picked.includes(g)}
          >
            <span className="genre-zh">{GENRE_ZH[g]}</span>
            {g}
          </button>
        ))}
      </div>

      {picked.length === 0 && <p className="muted">Pick a genre above.</p>}
      {picked.length > 0 && (
        <>
          {error && <p className="error">{error}</p>}
          {!loaded && <p className="muted">Loading…</p>}
          {loaded && !error && dramas.length === 0 && (
            <p className="muted">
              {picked.length > 1 ? `No drama is ${picked.join(' + ')} yet. Try fewer genres.` : `No ${picked[0]} dramas in the catalog yet.`}
            </p>
          )}
          <div className="grid">
            {dramas.map((d) => (
              <DramaCard key={d.id} drama={d} />
            ))}
          </div>
        </>
      )}
    </div>
  )
}

export default GenrePage
