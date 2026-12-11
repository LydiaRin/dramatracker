import type { Drama } from '../api'
import { AIR_LABEL, AIR_ZH } from '../airing'

// Complete / Airing / Upcoming tag. Airing pulses so dramas with new episodes stand out.
function AirBadge({ drama, className = '' }: { drama: Drama; className?: string }) {
  const status = drama.air_status
  if (!status) return null
  return (
    <span className={`air-badge air-${status} ${className}`}>
      <span className="air-badge-zh">{AIR_ZH[status]}</span>
      {AIR_LABEL[status]}
    </span>
  )
}

export default AirBadge
