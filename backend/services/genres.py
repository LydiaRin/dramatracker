from store.models import Drama
from services.llm import explain
from collections import Counter

GENRES = ["Romance", "Xianxia", "Wuxia", "Historical", "Palace", "Republican Era", "Modern", "Campus",
          "Youth", "Mystery", "Comedy", "Revenge", "Fantasy", "Family", "Business", "Political",
          "Sport", "Thriller"]

# A keyword counts for a genre if it contains one of these words
KEYWORD_MAP = {
    "Romance":    ["romance", "romantic", "love", "lovers", "marriage", "crush", "slow burn"],
    "Xianxia":    ["xianxia", "immortal", "cultivation", "deity", "god", "goddess", "celestial", "demon"],
    "Wuxia":      ["wuxia", "martial arts", "jianghu", "swordsman", "sect"],
    "Historical": ["ancient china", "historical", "dynasty", "period drama", "costume drama"],
    "Palace":     ["palace", "emperor", "empress", "concubine", "court intrigue", "royal"],
    "Modern":     ["modern", "contemporary", "office", "urban"],
    "Campus":     ["campus", "high school", "college", "university", "student"],
    "Mystery":    ["mystery", "detective", "murder", "investigation", "crime"],
    "Comedy":     ["comedy", "comedic", "funny"],
    "Revenge":    ["revenge", "vengeance"],
    "Fantasy":    ["fantasy", "magic", "time travel", "transmigration", "reincarnation"],
    "Family":     ["family", "siblings", "parenting"],
    "Business":   ["business", "ceo", "startup", "workplace"],
    "Thriller":   ["thriller", "suspense", "spy", "assassin"],
    "Republican Era": ["republic of china", "republican era", "1910s", "1920s", "1930s", "1940s",
                   "warlord", "shanghai bund", "sino-japanese war", "peking opera", "beiyang"],
    "Political":      ["politics", "political", "power struggle", "government", "corruption",
                    "official", "anti-corruption", "election", "coup", "conspiracy"],
    "Sport":          ["sports", "athlete", "esports", "e-sports", "basketball", "football", "soccer",
                    "volleyball", "badminton", "table tennis", "swimming", "fencing", "olympic", "coach"],
    "Youth":          ["youth", "coming of age", "teenager", "teen", "first love", "growing up",
                    "adolescence", "school life"],
}

# TMDB's broad TV genres, where they mean something for us
TMDB_MAP = {"Comedy": "Comedy", "Mystery": "Mystery", "Crime": "Mystery", "Sci-Fi & Fantasy": "Fantasy", "Family": "Family"}


def classify(drama: Drama) -> list[str]:
    counts = Counter()
    for k in (drama.keywords or "").split(", "):
        for genre, words in KEYWORD_MAP.items():
            if any(w in k.lower() for w in words):
                counts[genre] += 1
    for g in (drama.genres or "").split(", "):
        if g in TMDB_MAP:
            counts[TMDB_MAP[g]] += 1
    if not counts and drama.overview:
        # No keyword or TMDB genre matched: let qwen read the synopsis
        counts.update(llm_genres(drama))
    # Strongest genres first; ties keep the order of GENRES
    ranked = sorted(counts, key=lambda g: (-counts[g], GENRES.index(g)))
    # Many keywords give many weak one-off matches: keep only the genres matched twice or more,
    # unless that leaves nothing (dramas with few keywords)
    strong = [g for g in ranked if counts[g] >= 2]
    return (strong or ranked)[:5]


def llm_genres(drama: Drama) -> set[str]:
    # Fallback for dramas with no usable keywords or TMDB genres: qwen reads the synopsis
    prompt = f"""Pick the genres of this Chinese drama from this list only: {", ".join(GENRES)}.
                 Title: {drama.title}. Synopsis: {drama.overview}
                 Answer with the genre names separated by commas, nothing else."""
    answer = explain(prompt)
    # Keep only real genre names: qwen sometimes adds words or punctuation
    return {g.strip() for g in answer.split(",")} & set(GENRES)