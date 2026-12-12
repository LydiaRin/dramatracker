import re
from collections import Counter

from store.models import Drama
from services.llm import explain

GENRES = ["Romance", "Xianxia", "Wuxia", "Historical", "Palace", "Inner Court", "Political",
          "20th Century", "Modern", "Campus", "Youth", "Slice of Life", "Family",
          "Mystery", "Thriller", "Espionage", "Military", "Revenge", "Comedy", "Fantasy", "Transmigration", "Rebirth", "Sci-Fi",
          "Business", "Medical", "Legal", "Sport", "Bromance / BL"]

# A keyword counts for a genre if it contains one of these as a whole word, or as a phrase for
# multi-word entries. Whole words only: "romance" must not match "bromance", "coup" not "couple".
KEYWORD_MAP = {
    "Romance":    ["romance", "romantic", "romantic comedy", "lovers", "love triangle", "first love",
                   "love at first sight", "falling in love", "in love", "enemies to lovers",
                   "friends to lovers", "slow burn", "sweet romance", "marriage", "arranged marriage",
                   "contract marriage", "fake relationship", "wedding", "crush", "dating", "couple"],
    "Xianxia":    ["xianxia", "xuanhuan", "immortal", "immortals", "cultivation", "cultivator", "deity",
                   "deities", "god", "gods", "goddess", "celestial", "heaven", "heavenly", "demon",
                   "demons", "three realms", "mortal realm", "tribulation", "fox spirit",
                   "nine-tailed fox", "chinese mythology", "shenmo"],
    # Fighting alone isn't wuxia: these need the jianghu (see SUPPORT_ONLY for "martial arts")
    "Wuxia":      ["wuxia", "jianghu", "swordsman", "swordswoman", "sect", "sects", "pugilist",
                   "martial arts world", "martial arts sect", "knight-errant", "wulin"],
    "Historical": ["ancient china", "historical", "historical drama", "history", "chinese history",
                   "dynasty", "dynasties", "period drama", "costume drama", "imperial china",
                   "tang dynasty", "song dynasty", "ming dynasty", "qing dynasty", "han dynasty",
                   "three kingdoms", "warring states"],
    "Palace":     ["palace", "imperial palace", "palace intrigue", "harem", "emperor", "empress",
                   "concubine", "consort", "prince", "princess", "royal", "royalty", "royal family",
                   "imperial court", "court intrigue", "eunuch", "king", "queen"],
    # 宅斗: scheming inside a noble household (wives, concubines' children, stepmothers, inheritance)
    "Inner Court":    ["zhaidou", "household intrigue", "mansion intrigue", "inner court",
                   "inner courtyard", "noble family", "aristocratic family", "family feud",
                   "stepmother", "stepsister", "half-sister", "illegitimate child",
                   "illegitimate daughter", "concubine's daughter", "main wife", "marquis"],
    "Political":  ["politics", "political", "political intrigue", "power struggle", "court intrigue",
                   "conspiracy", "scheme", "scheming", "strategist", "throne", "succession",
                   "crown prince", "usurpation", "usurper", "coup", "rebellion", "treason",
                   "chancellor", "minister", "prime minister", "government", "corruption",
                   "anti-corruption", "official", "officials", "election"],
    # From the Republic (1912) to the end of the century: 民国 and 年代 dramas together
    "20th Century": ["20th century", "republic of china", "republican era", "republican china",
                   "minguo", "1900s", "1910s", "1920s", "1930s", "1940s", "1950s", "1960s",
                   "1970s", "1980s", "1990s", "warlord", "warlords", "old shanghai", "shanghai bund",
                   "sino-japanese war", "anti-japanese war", "beiyang", "kuomintang",
                   "peking opera", "cultural revolution", "reform and opening up", "niandai"],
    "Modern":     ["modern", "modern day", "present day", "contemporary", "urban", "city life",
                   "office", "office romance", "21st century"],
    "Campus":     ["campus", "school", "high school", "college", "university", "student", "students",
                   "classmate", "classmates", "school life"],
    "Youth":      ["youth", "youth drama", "coming of age", "teenager", "teenagers", "teen",
                   "first love", "growing up", "adolescence", "friendship"],
    "Slice of Life": ["slice of life", "everyday life", "daily life", "healing", "countryside",
                   "rural life", "small town", "found family"],
    "Family":     ["family drama", "family relationships", "family conflict", "sibling rivalry",
                   "difficult childhood", "parenting", "siblings",
                   "brother sister relationship", "mother daughter relationship",
                   "father son relationship", "single mother", "single father", "divorce"],
    "Mystery":    ["mystery", "detective", "murder", "investigation", "crime", "whodunit",
                   "serial killer", "police", "forensic", "cold case", "unsolved case"],
    "Thriller":   ["thriller", "suspense", "psychological thriller", "crime thriller", "hostage",
                   "kidnapping", "manhunt"],
    # 谍战 and its ancient cousins: spies, assassins and infiltrators with a hidden identity
    "Espionage":  ["spy", "spies", "espionage", "undercover", "secret agent", "double agent",
                   "spy war", "mole", "intelligence agent", "codebreaker", "assassin", "assassins",
                   "infiltration", "secret identity", "hidden identity", "disguise", "secret mission"],
    "Military":   ["military", "army", "soldier", "soldiers", "war", "war drama", "battlefield",
                   "battle", "special forces", "navy", "air force", "military academy", "veteran"],
    "Revenge":    ["revenge", "vengeance", "avenge", "avenger", "vendetta", "retribution", "betrayal"],
    "Comedy":     ["comedy", "romantic comedy", "comedic", "funny", "humor", "sitcom", "parody"],
    "Fantasy":    ["fantasy", "magic", "supernatural", "reincarnation", "body swap", "ghost",
                   "spirit", "monster", "dragon", "mythology"],
    # 穿越 / 穿书: thrown into another time, or into a novel or game
    "Transmigration": ["transmigration", "transmigrated", "time travel", "time traveler",
                   "time traveller", "isekai", "parallel world", "book transmigration",
                   "trapped in a novel", "trapped in a book", "inside a novel", "game world"],
    # 重生: dies and wakes up earlier in her own life, usually to set things right
    "Rebirth":    ["rebirth", "reborn", "second chance", "second life"],
    "Sci-Fi":     ["science fiction", "sci-fi", "time loop", "artificial intelligence", "robot",
                   "android", "alien", "space", "future", "dystopia", "virtual reality"],
    "Business":   ["business", "ceo", "startup", "company", "corporate", "entrepreneur",
                   "stock market", "finance", "investment", "workplace"],
    "Medical":    ["doctor", "doctors", "hospital", "surgeon", "medical", "medical drama", "nurse",
                   "physician", "traditional chinese medicine"],
    "Legal":      ["lawyer", "attorney", "prosecutor", "judge", "courtroom", "legal drama",
                   "law firm", "trial"],
    "Sport":      ["sports", "sport", "athlete", "esports", "e-sports", "basketball", "football",
                   "soccer", "volleyball", "badminton", "table tennis", "swimming", "fencing",
                   "olympic", "olympics", "coach"],
    # Mainland censorship turns BL adaptations into on-screen "bromances", so fans look for both
    "Bromance / BL": ["bromance", "boys' love", "boys love", "bl", "bl drama", "danmei",
                   "based on danmei", "dangai"],
}

# Words that strengthen a genre already found, but can't add it on their own:
# a general who fights isn't wuxia, a drama with a ghost scene isn't fantasy
SUPPORT_ONLY = {
    "Wuxia": ["martial arts", "martial artist", "kung fu", "sword fighting", "swordplay"],
}

# Some genres show more clearly in the synopsis than in TMDB's keywords
OVERVIEW_MAP = {
    "Political": ["throne", "crown prince", "court", "imperial court", "scheming", "scheme", "schemes",
                  "conspire", "conspires", "conspiracy", "plots", "plotted", "chancellor", "minister",
                  "officials", "power", "power struggle", "power struggles", "rebellion", "rebels",
                  "usurp", "treason", "heir", "faction", "factions", "regent", "edict", "eunuchs"],
    "Palace":    ["emperor", "empress", "crown prince", "crown princess", "consort", "concubines",
                  "harem", "palace", "imperial", "princess", "prince"],
    "Inner Court": ["household", "marquis", "concubine", "concubines", "concubine-born",
                  "born to a concubine", "concubine's", "father's concubine", "daughter of a concubine",
                  "main wife", "first wife", "second wife", "wives", "legitimate", "illegitimate",
                  "stepmother", "stepsister", "half-sister", "half-brother", "matriarch", "grandmother",
                  "family members", "daughter of an official", "official's daughter", "unfavored",
                  "unfavoured", "mistreated", "inherit", "dowry", "inner courtyard", "noble family"],
    "Espionage": ["spy", "spies", "espionage", "undercover", "infiltrate", "infiltrates",
                  "infiltrated", "disguised", "disguise", "disguising", "assassin", "assassins",
                  "mission", "secretly tasked", "secret identity", "hidden identity", "in hiding",
                  "double agent", "secret agent", "mole", "intelligence", "guards", "dark guards"],
    "Revenge":   ["revenge", "avenge", "avenges", "vengeance", "vendetta", "falsely accused", "framed",
                  "wronged", "sole survivor", "massacred", "massacre", "beheaded", "family's fall",
                  "truth behind", "betrayal", "betrayed"],
    "Mystery":   ["investigate", "investigates", "investigation", "case", "cases", "murder",
                  "murders", "coroner", "detective", "sleuth", "truth behind", "suspicious",
                  "conspiracy", "criminal", "clues"],
    "Wuxia":     ["jianghu", "wulin", "sect", "sects", "pugilist", "pugilistic", "martial world",
                  "martial arts world", "disciple", "disciples", "duel", "assassin guild",
                  "swordsman", "knight-errant"],
    "Xianxia":   ["immortal", "immortals", "deity", "deities", "god", "gods", "goddess", "demon",
                  "demons", "demon king", "celestial", "heavenly", "realms", "six realms",
                  "three realms", "mortal realm", "cultivator", "cultivation", "primordial",
                  "nine-tailed fox", "fox spirit", "spirit", "true god"],
    "Transmigration": ["time travel", "time travels", "back in time", "travels back", "transmigrates",
                  "transmigrated", "transmigrator", "in the body of", "into the body of", "wakes up as",
                  "novel", "world of a novel", "pulled into", "the original story", "the plot",
                  "cannon fodder", "villainous", "villainess", "supporting character", "modern-day",
                  "21st century", "memories of the 21st century", "from the future", "mission system"],
    "Rebirth":   ["reborn", "rebirth", "second chance", "second life", "wakes up years",
                  "years in the past", "back to the day", "given another chance", "previous life",
                  "past life", "memories of her past", "memories of his past", "regrets"],
}
# Fewer than this many different words is a passing mention ("crown prince" in a romance,
# one "demon" in a palace drama). Genres with very telltale words need only 2.
MIN_OVERVIEW_HITS = {"Political": 3, "Palace": 3, "Inner Court": 3, "Espionage": 2, "Revenge": 2,
                     "Mystery": 2, "Wuxia": 2, "Xianxia": 2, "Transmigration": 2, "Rebirth": 2}

# TMDB's broad TV genres, where they mean something for us
TMDB_MAP = {"Comedy": "Comedy", "Mystery": "Mystery", "Crime": "Mystery",
            "Sci-Fi & Fantasy": "Fantasy", "Family": "Family", "War & Politics": "Military"}

# Invented worlds and later periods aren't "Historical", which means the dynasties' real past
NOT_HISTORICAL = ("Xianxia", "Wuxia", "20th Century", "Sci-Fi")
# Palace means an imperial court on earth: celestial palaces and modern settings don't count
NOT_PALACE = ("Xianxia", "20th Century", "Modern", "Sci-Fi")
# Inner Court is the dynasties' noble households: not jianghu, immortal realms or modern families
NOT_INNER_COURT = ("Xianxia", "Wuxia", "20th Century", "Modern", "Sci-Fi")


def matches(text: str, words_in_text: list[str], w: str) -> bool:
    # Multi-word entries ("martial arts") match as a phrase, single words only as a whole word
    return (w in text) if " " in w else (w in words_in_text)


def classify(drama: Drama) -> list[str]:
    counts = Counter()
    for k in (drama.keywords or "").split(", "):
        k = k.lower()
        words_in_k = re.findall(r"[a-z0-9'-]+", k)
        for genre, words in KEYWORD_MAP.items():
            if any(matches(k, words_in_k, w) for w in words):
                counts[genre] += 1
    for k in (drama.keywords or "").split(", "):
        k = k.lower()
        words_in_k = re.findall(r"[a-z0-9'-]+", k)
        for genre, words in SUPPORT_ONLY.items():
            if genre in counts and any(matches(k, words_in_k, w) for w in words):
                counts[genre] += 1
    for g in (drama.genres or "").split(", "):
        if g in TMDB_MAP:
            counts[TMDB_MAP[g]] += 1
    text = (drama.overview or "").lower()
    words_in_text = re.findall(r"[a-z0-9'-]+", text)
    for genre, words in OVERVIEW_MAP.items():
        hits = sum(1 for w in words if matches(text, words_in_text, w))
        if hits >= MIN_OVERVIEW_HITS[genre]:
            counts[genre] += hits
    if not counts and drama.overview:
        # Nothing matched: let qwen read the synopsis
        counts.update(llm_genres(drama))
    if any(g in counts for g in NOT_HISTORICAL) or counts["Fantasy"] > counts["Historical"]:
        counts.pop("Historical", None)
    # A wuxia story with a princess in it is still wuxia: Palace stays only if it outweighs the jianghu
    if any(g in counts for g in NOT_PALACE) or counts["Wuxia"] >= counts["Palace"] > 0:
        counts.pop("Palace", None)
    # A family drama set in the dynasties is an inner-court drama (Minglan's TMDB entry only says
    # "family relationships, sibling rivalry"): its Family becomes Inner Court
    if counts["Family"] and (counts["Historical"] or counts["Palace"]):
        counts["Inner Court"] += counts.pop("Family")
    if any(g in counts for g in NOT_INNER_COURT):
        counts.pop("Inner Court", None)
    # Every matched genre, strongest first (ties keep the order of GENRES);
    # the frontend shows only the first few
    return sorted(counts, key=lambda g: (-counts[g], GENRES.index(g)))


def llm_genres(drama: Drama) -> set[str]:
    # Fallback for dramas with no usable keywords or TMDB genres: qwen reads the synopsis
    prompt = f"""Pick the genres of this Chinese drama from this list only: {", ".join(GENRES)}.
                 Title: {drama.title}. Synopsis: {drama.overview}
                 Answer with the genre names separated by commas, nothing else."""
    answer = explain(prompt)
    # Keep only real genre names: qwen sometimes adds words or punctuation
    return {g.strip() for g in answer.split(",")} & set(GENRES)