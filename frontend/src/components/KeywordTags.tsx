import { useState } from 'react'
import type { Drama } from '../api'
import { keywordList } from '../keywords'

// TMDB keywords as small tags. Its TV genres are broad ("Drama", "Action & Adventure"),
// so keywords are where "romance", "xianxia" or "revenge" actually show up.
function KeywordTags({ drama, limit = 10 }: { drama: Drama; limit?: number }) {
  const [all, setAll] = useState(false)
  const words = keywordList(drama)
  if (words.length === 0) return null
  const shown = all ? words : words.slice(0, limit)
  return (
    <div className="keyword-tags">
      {shown.map((k) => (
        <span key={k} className="keyword-tag">
          {k}
        </span>
      ))}
      {words.length > limit && (
        <button type="button" className="keyword-more" onClick={() => setAll((v) => !v)}>
          {all ? 'Less' : `+${words.length - limit} more`}
        </button>
      )}
    </div>
  )
}

export default KeywordTags
