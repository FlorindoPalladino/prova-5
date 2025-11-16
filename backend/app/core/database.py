"""
Setup database con SQLAlchemy.
Gestisce connessione PostgreSQL e sessioni.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool
from redis import Redis

from app.core.config import settings

# SQLAlchemy Engine
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
)

# Session Factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class per modelli
Base = declarative_base()

# Redis Client
redis_client = Redis.from_url(settings.REDIS_URL, decode_responses=True)


def get_db():
    """
    Dependency per ottenere session database.
    Usare con Depends() in FastAPI.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_redis():
    """
    Dependency per ottenere Redis client.
    """
    return redis_client
