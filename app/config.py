from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    openai_model: str
    sqlite_db_path: Path
    allowed_table: str = "sales"

    @property
    def sqlite_uri(self) -> str:
        return f"sqlite:///{self.sqlite_db_path.as_posix()}"


def get_settings() -> Settings:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not set. Add it to your .env file.")

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"
    db_path = Path(os.getenv("QUERYFORGE_DB_PATH", "sales.db"))

    return Settings(
        openai_api_key=api_key,
        openai_model=model,
        sqlite_db_path=db_path,
    )
