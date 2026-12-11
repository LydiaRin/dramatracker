import type { CSSProperties } from 'react'
import { Link } from 'react-router-dom'
import type { Drama } from '../api'
import Poster from './Poster'
import AirBadge from './AirBadge'

function DramaCard({ drama, rank }: { drama: Drama; rank?: number }) {
  // Each card glows in its own drama's colour on hover
  const style = drama.accent ? ({ '--card-accent': drama.accent } as CSSProperties) : undefined
  return (
    <Link to={`/drama/${drama.id}`} className="drama-card drama-card-link" style={style}>
      <div className="poster-wrap">
        <Poster path={drama.poster_path} title={drama.title} fallback={drama.original_title} />
        {rank !== undefined && <span className="rank">{rank}</span>}
        {/* Only airing and upcoming get a corner tag; "complete" is the normal case */}
        {drama.air_status && drama.air_status !== 'complete' && <AirBadge drama={drama} className="card-badge" />}
      </div>
      <div className={rank !== undefined ? 'card-text with-rank' : 'card-text'}>
        <div className="card-title">{drama.title}</div>
        {drama.original_title && <div className="card-zh">{drama.original_title}</div>}
        {drama.categories && drama.categories.length > 0 && (
          <div className="card-genres">{drama.categories.slice(0, 2).join(' · ')}</div>
        )}
      </div>
    </Link>
  )
}

export default DramaCard
