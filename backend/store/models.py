from datetime import datetime, timezone, date
from sqlalchemy import Integer, SmallInteger, String, DateTime, ForeignKey, UniqueConstraint, Date, Boolean, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import ARRAY
from pgvector.sqlalchemy import Vector

class Base(DeclarativeBase):
    pass

class Drama(Base):
    __tablename__ = "dramas"
    id: Mapped[int] = mapped_column(primary_key=True)
    tmdb_id: Mapped[int] = mapped_column(Integer, unique=True)
    title: Mapped[str] = mapped_column(String)
    original_title: Mapped[str | None] = mapped_column(String)
    total_episodes: Mapped[int | None]
    runtime_minutes: Mapped[int | None]                        # length of one episode
    air_status: Mapped[str | None] = mapped_column(String(10))  # "complete" | "airing" | "upcoming"
    first_air_date: Mapped[date | None] = mapped_column(Date)
    last_air_date: Mapped[date | None] = mapped_column(Date)
    episodes_aired: Mapped[int | None]
    next_episode_number: Mapped[int | None]
    next_episode_date: Mapped[date | None] = mapped_column(Date)
    poster_path: Mapped[str | None]
    overview: Mapped[str | None] =mapped_column(Text)
    genres: Mapped[str | None]
    categories: Mapped[list[str] | None] = mapped_column(ARRAY(String))  
    keywords: Mapped[str | None] = mapped_column(Text)   # TMDB keywords, "romance, xianxia, revenge"
    embedding: Mapped[list[float] | None] = mapped_column(Vector(1024))
    backdrop_path: Mapped[str | None]                     # wide TMDB image for the Home hero
    accent: Mapped[str | None] = mapped_column(String(7))  # poster's main colour, "#RRGGBB"
    # qwen's "why you might like it", cached because it takes 10-30 s to generate on CPU
    reason: Mapped[str | None] = mapped_column(Text)
    last_synced_at: Mapped[datetime] = mapped_column(
                    DateTime(timezone=True), 
                    default=lambda: datetime.now(timezone.utc))
    
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    # Free-text steering for the Discover deck ("something light, modern setting"),
    # qwen's rewrite of it as a drama description, and the embedding of that rewrite
    direction: Mapped[str | None] = mapped_column(Text)
    direction_description: Mapped[str | None] = mapped_column(Text)
    direction_embedding: Mapped[list[float] | None] = mapped_column(Vector(1024))

class WatchlistEntry(Base):
    __tablename__ = "watchlist_entries"
    __table_args__ = (UniqueConstraint("user_id", "drama_id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    drama_id: Mapped[int] = mapped_column(ForeignKey("dramas.id"))
    status: Mapped[str] = mapped_column(default="watching")
    current_episode: Mapped[int] = mapped_column(default=0)
    platform_id: Mapped[int | None] = mapped_column(ForeignKey("platforms.id"))
    rewatch: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    rating: Mapped[int | None] = mapped_column(SmallInteger)
    platform: Mapped["Platform | None"] = relationship()
    drama: Mapped["Drama"] = relationship()

class DismissedDrama(Base):
    __tablename__ = "dismissed_dramas"
    __table_args__ = (UniqueConstraint("user_id", "drama_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    drama_id: Mapped[int] = mapped_column(ForeignKey("dramas.id"))    

class Platform(Base):
    __tablename__ = "platforms"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)
    tmdb_provider_id: Mapped[int | None] = mapped_column(unique=True)
    logo_path: Mapped[str | None]

class DramaPlatform(Base):
    __tablename__ = "drama_platforms"
    __table_args__ = (UniqueConstraint("drama_id", "platform_id", "region", "type"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    drama_id: Mapped[int] = mapped_column(ForeignKey("dramas.id"))
    platform_id: Mapped[int] = mapped_column(ForeignKey("platforms.id"))
    region: Mapped[str] = mapped_column(default="US")
    type: Mapped[str]            # "flatrate", "ads", "buy", "rent"
    platform: Mapped["Platform"] = relationship()

class Subscription(Base):
    __tablename__ = "subscriptions"
    __table_args__ = (UniqueConstraint("user_id", "platform_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    platform_id: Mapped[int] = mapped_column(ForeignKey("platforms.id"))
    tier: Mapped[str] = mapped_column(default="free")
    renewal_date: Mapped[date | None] = mapped_column(Date)
    platform: Mapped["Platform"] = relationship()