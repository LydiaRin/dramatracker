// Our C-drama genres, in the same order as GENRES in backend/services/genres.py
// (the backend ranks each drama's genres; this order is only used for lists of all genres)
export const GENRES = [
  'Romance', 'Xianxia', 'Wuxia', 'Historical', 'Palace', 'Republican Era', 'Modern', 'Campus',
  'Youth', 'Mystery', 'Comedy', 'Revenge', 'Fantasy', 'Family', 'Business', 'Political',
  'Sport', 'Thriller',
] as const

// The names the fandom uses in Chinese, shown in brush next to the English
export const GENRE_ZH: Record<string, string> = {
  Romance: '爱情',
  Xianxia: '仙侠',
  Wuxia: '武侠',
  Historical: '古装',
  Palace: '宫廷',
  'Republican Era': '民国',
  Modern: '都市',
  Campus: '校园',
  Youth: '青春',
  Mystery: '悬疑',
  Comedy: '喜剧',
  Revenge: '复仇',
  Fantasy: '奇幻',
  Family: '家庭',
  Business: '商战',
  Political: '权谋',
  Sport: '体育',
  Thriller: '惊悚',
}

// A drama stores every genre it matched, strongest first; past this many they are mostly weak matches
export const SHOWN_GENRES = 5

// Genre filters live in the URL as ?genre=Romance&genre=Xianxia (dramas must have all of them)
export function genreQuery(genres: readonly string[]): string {
  return genres.map((g) => `genre=${encodeURIComponent(g)}`).join('&')
}

// Add the genre if it isn't picked yet, remove it if it is
export function toggleGenre(genres: readonly string[], g: string): string[] {
  return genres.includes(g) ? genres.filter((x) => x !== g) : [...genres, g]
}
