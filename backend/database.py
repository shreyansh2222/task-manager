import logging
from collections.abc import AsyncGenerator

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from backend.core.config import settings
from backend.models import Base

logger = logging.getLogger("task-manager")


engine = create_async_engine(
    settings.sqlalchemy_database_url,
    echo=False,
    future=True,
    # SQLite async driver uses aiosqlite; this keeps compatibility across environments.
    connect_args={"check_same_thread": False} if settings.sqlalchemy_database_url.startswith("sqlite+") else {},
)

SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def init_db() -> None:
    """Create database tables if they don't already exist."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency-injected DB session.
    """
    try:
        async with SessionLocal() as session:
            yield session
    except SQLAlchemyError:
        logger.exception("Database session failure")
        raise

