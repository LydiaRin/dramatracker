from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import datetime, timezone, date
import httpx
from statistics import mean

from store.models import Drama, Platform, DramaPlatform
from services.tmdb import get_drama, get_watch_providers
from services.llm import embedding_text, embed
from services.accent import poster_accent
from services.genres import classify

def get_or_create_platform(db: Session, tmdb_provider_id: int, name: str, logo_path: str | None):
    existing = db.scalar(select(Platform).where(Platform.tmdb_provider_id == tmdb_provider_id))
    if existing:
        return existing
    platform = Platform(tmdb_provider_id=tmdb_provider_id, name=name, logo_path=logo_path)
    db.add(platform)
    db.commit()
    db.refresh(platform)
    return platform

def sync_providers(db: Session, drama: Drama, region="US"):
    results = get_watch_providers(drama.tmdb_id)
    country = results.get(region, {})

    for type in ["flatrate", "ads", "buy", "rent"]:
        for provider in country.get(type, []):
            platform = get_or_create_platform(db, provider["provider_id"], 
                                provider["provider_name"], provider.get("logo_path"))
            existing = db.scalar(select(DramaPlatform).where(
                                    DramaPlatform.drama_id == drama.id,
                                    DramaPlatform.platform_id == platform.id,
                                    DramaPlatform.region == region,
                                    DramaPlatform.type == type,
                                    ))
            if existing is None:
                db.add(DramaPlatform(drama_id=drama.id, platform_id=platform.id,
                                    region=region, type=type))
    db.commit()

def upsert_drama(db: Session, data: dict) -> Drama:
    drama = db.scalar(select(Drama).where(Drama.tmdb_id == data["id"]))
    if drama is None:
        drama = Drama(tmdb_id=data["id"])
        db.add(drama)
    drama.title = data["name"]
    drama.original_title = data.get("original_name")
    drama.total_episodes = data.get("number_of_episodes")
    drama.total_episodes = data.get("number_of_episodes")
    for key, value in air_info(data).items():
        setattr(drama, key, value)
    drama.poster_path = data.get("poster_path")
    drama.poster_path = data.get("poster_path")
    drama.backdrop_path = data.get("backdrop_path")
    try:
        drama.accent = poster_accent(drama.poster_path)
    except httpx.HTTPError:
        pass  # keep the old colour (or none); the next sync tries again
    drama.overview = data.get("overview") or None
    drama.genres = ", ".join(g["name"] for g in data.get("genres", [])) or None
    drama.keywords = ", ".join(k["name"] for k in data.get("keywords", {}).get("results", [])) or None
    try:
        drama.categories = classify(drama)
    except httpx.HTTPError:
        pass   # qwen unreachable and no keyword matched: scripts/classify.py fills it later
    if drama.overview:
        try:
            drama.embedding = embed(embedding_text(drama))
        except httpx.HTTPError:
            pass
    drama.last_synced_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(drama)
    sync_providers(db, drama)
    return drama

def get_or_create_drama(tmdb_id: int, db: Session):
    existing = db.scalar(select(Drama).where(Drama.tmdb_id == tmdb_id))
    if existing:
        return existing
    return upsert_drama(db, get_drama(tmdb_id))

def air_info(data: dict) -> dict:
    status = data.get("status")                                   # fixed: .get, so odd entries don't crash
    number_of_episodes = data.get("number_of_episodes")           # fixed
    times = data.get("episode_run_time") or []
    last = data.get("last_episode_to_air")    # dict or None
    nxt = data.get("next_episode_to_air")     # dict or None
    last_number = last["episode_number"] if last else 0
    next_number = nxt["episode_number"] if nxt else None          # fixed: was next[...], the built-in
    seasons = data.get("seasons", [])                              # fixed: .get with an empty default

    if status == "Ended" or status == "Canceled":
        airing_status = "complete"
        episodes_aired = number_of_episodes
    elif last is not None:
        airing_status = "airing"
        # Earlier seasons count too; season 0 holds specials, so it is skipped
        earlier = sum(s["episode_count"] for s in seasons if 0 < s["season_number"] < last["season_number"])
        episodes_aired = earlier + last_number
    else:
        airing_status = "upcoming"
        episodes_aired = 0                                         # fixed: typo episode_aired

    # TMDB's episode_run_time is often empty for C-dramas: fall back to the last episode's runtime
    runtime = round(mean(times)) if times else (last or {}).get("runtime")
    return {
        "air_status": airing_status,
        "episodes_aired": episodes_aired,
        "runtime_minutes": runtime,
        "first_air_date": parse_date(data.get("first_air_date")),
        "last_air_date": parse_date(data.get("last_air_date")),
        "next_episode_date": parse_date(nxt["air_date"]) if nxt else None,
        "next_episode_number": next_number,
    }


def parse_date(s: str | None) -> date | None:
    # TMDB sends "YYYY-MM-DD", or None / "" when the date is unknown
    return date.fromisoformat(s) if s else None
