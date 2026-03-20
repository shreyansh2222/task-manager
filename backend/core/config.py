import os
from pathlib import Path

from pydantic import BaseModel, Field


class Settings(BaseModel):
    """
    Lightweight configuration.

    We avoid heavy configuration frameworks to keep the project simple and robust.
    """

    sqlite_db_path: str = Field(
        default="task_manager.db",
        description="SQLite file path (absolute or relative to project root).",
    )

    cors_allow_all_origins: bool = Field(
        default=True,
        description="When true, allow all origins (development convenience).",
    )

    @property
    def sqlalchemy_database_url(self) -> str:
        # SQLAlchemy async URL for SQLite.
        # Use absolute path to avoid surprises when running from different directories.
        db_path = Path(self.sqlite_db_path)
        if not db_path.is_absolute():
            # project root is two levels above: backend/core/config.py -> project root
            db_path = Path(__file__).resolve().parents[2] / self.sqlite_db_path
        return f"sqlite+aiosqlite:///{db_path.as_posix()}"


settings = Settings(
    sqlite_db_path=os.getenv("SQLITE_DB_PATH", "task_manager.db"),
    cors_allow_all_origins=os.getenv("CORS_ALLOW_ALL_ORIGINS", "true").lower() == "true",
)

