import type { Drama } from './api'

// TMDB keywords arrive as one comma-separated string; pages want them as a list
export function keywordList(drama: Drama): string[] {
  return (drama.keywords ?? '')
    .split(',')
    .map((k) => k.trim())
    .filter(Boolean)
}
