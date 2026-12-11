import type { Drama } from './api'

// Everything the pages say about where a drama is in its broadcast, in one place

export const AIR_LABEL = { complete: 'Complete', airing: 'Airing', upcoming: 'Upcoming' } as const
export const AIR_ZH = { complete: '完结', airing: '连载', upcoming: '待播' } as const

// "2026-12-18" -> a Date at local midnight (new Date("2026-12-18") would be UTC and can shift a day)
function localDate(iso: string): Date {
  const [y, m, d] = iso.split('-').map(Number)
  return new Date(y, m - 1, d)
}

export function shortDate(iso: string | null | undefined): string | null {
  if (!iso) return null
  return localDate(iso).toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })
}

export function monthYear(iso: string | null | undefined): string | null {
  if (!iso) return null
  return localDate(iso).toLocaleDateString('en-US', { month: 'short', year: 'numeric' })
}

/** The last episode she can actually watch: the aired count while airing, the total once complete. */
export function watchableEpisodes(d: Drama): number | null {
  if (d.air_status === 'airing' || d.air_status === 'upcoming') return d.episodes_aired ?? 0
  return d.total_episodes
}

/** Episodes that are out but she hasn't watched yet (only meaningful while a drama airs). */
export function newEpisodes(d: Drama, currentEpisode: number): number {
  if (d.air_status !== 'airing' || d.episodes_aired == null) return 0
  return Math.max(0, d.episodes_aired - currentEpisode)
}

/** "12 of 40 aired · ep 13 on Thu, Dec 18", or null when there is nothing to say. */
export function airLine(d: Drama): string | null {
  if (d.air_status === 'airing') {
    const parts = [d.total_episodes ? `${d.episodes_aired ?? 0} of ${d.total_episodes} aired` : `${d.episodes_aired ?? 0} aired`]
    const next = shortDate(d.next_episode_date)
    if (next) parts.push(`ep ${d.next_episode_number ?? (d.episodes_aired ?? 0) + 1} on ${next}`)
    return parts.join(' · ')
  }
  if (d.air_status === 'upcoming') {
    const start = shortDate(d.next_episode_date ?? d.first_air_date)
    return start ? `Premieres ${start}` : 'Premiere date not announced'
  }
  return null
}

/** "Mar 2024 – Apr 2024", "Since Mar 2024", or null. */
export function airRange(d: Drama): string | null {
  const from = monthYear(d.first_air_date)
  if (!from) return null
  if (d.air_status === 'complete') {
    const to = monthYear(d.last_air_date)
    return to && to !== from ? `${from} – ${to}` : from
  }
  return d.air_status === 'airing' ? `Since ${from}` : null
}

export function runtimeLabel(d: Drama): string | null {
  return d.runtime_minutes ? `~${d.runtime_minutes} min` : null
}


