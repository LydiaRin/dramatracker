// Our C-drama genres, in the same order as GENRES in backend/services/genres.py
// (the backend ranks each drama's genres; this order is only used for lists of all genres)
export const GENRES = [
  'Romance', 'Xianxia', 'Wuxia', 'Historical', 'Palace', 'Inner Court', 'Political',
  '20th Century', 'Modern', 'Campus', 'Youth', 'Slice of Life', 'Family',
  'Mystery', 'Thriller', 'Espionage', 'Military', 'Revenge', 'Comedy', 'Fantasy', 'Transmigration', 'Rebirth', 'Sci-Fi',
  'Business', 'Medical', 'Legal', 'Sport', 'Bromance / BL',
] as const

// The names the fandom uses in Chinese, shown in brush next to the English
export const GENRE_ZH: Record<string, string> = {
  Romance: '爱情',
  Xianxia: '仙侠',
  Wuxia: '武侠',
  Historical: '古装',
  Palace: '宫廷',
  'Inner Court': '宅斗',
  Political: '权谋',
  '20th Century': '民国·年代',
  Modern: '都市',
  Campus: '校园',
  Youth: '青春',
  'Slice of Life': '生活',
  Family: '家庭',
  Mystery: '悬疑',
  Thriller: '惊悚',
  Espionage: '谍战',
  Military: '军旅',
  Revenge: '复仇',
  Comedy: '喜剧',
  Fantasy: '奇幻',
  Transmigration: '穿越',
  Rebirth: '重生',
  'Sci-Fi': '科幻',
  Business: '商战',
  Medical: '医疗',
  Legal: '律政',
  Sport: '体育',
  'Bromance / BL': '耽改',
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
