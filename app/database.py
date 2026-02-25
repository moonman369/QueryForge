from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from langchain_community.utilities import SQLDatabase

from app.config import Settings


class DatabaseError(RuntimeError):
    """Raised when database operations fail."""


def ensure_database_exists(settings: Settings) -> None:
    if not Path(settings.sqlite_db_path).exists():
        raise DatabaseError(
            f"Database file not found: {settings.sqlite_db_path}. "
            "Create sales.db in the project root."
        )


def get_sql_database(settings: Settings) -> SQLDatabase:
    ensure_database_exists(settings)
    return SQLDatabase.from_uri(
        settings.sqlite_uri,
        include_tables=[settings.allowed_table],
        sample_rows_in_table_info=3,
    )


def execute_select_query(sql_query: str, settings: Settings) -> list[dict[str, Any]]:
    ensure_database_exists(settings)

    db_file = settings.sqlite_db_path.as_posix()
    connection_uri = f"file:{db_file}?mode=ro"

    try:
        with sqlite3.connect(connection_uri, uri=True) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute(sql_query)
            return [dict(row) for row in cursor.fetchall()]
    except sqlite3.Error as exc:
        raise DatabaseError(f"Failed to execute query: {exc}") from exc
