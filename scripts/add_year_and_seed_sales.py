from __future__ import annotations

import argparse
import random
import sqlite3
from datetime import datetime
from pathlib import Path

MONTHS = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]


def ensure_sales_table(conn: sqlite3.Connection) -> None:
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY,
            month TEXT,
            revenue FLOAT,
            year INTEGER
        )
        """
    )


def get_columns(conn: sqlite3.Connection, table_name: str) -> set[str]:
    rows = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    return {row[1].lower() for row in rows}


def ensure_year_column(conn: sqlite3.Connection) -> bool:
    columns = get_columns(conn, "sales")
    required = {"id", "month", "revenue"}
    missing = required - columns
    if missing:
        missing_text = ", ".join(sorted(missing))
        raise RuntimeError(f"sales table is missing required columns: {missing_text}")

    if "year" in columns:
        return False

    conn.execute("ALTER TABLE sales ADD COLUMN year INTEGER")
    return True


def backfill_year(conn: sqlite3.Connection, backfill_year: int) -> int:
    cursor = conn.execute("UPDATE sales SET year = ? WHERE year IS NULL", (backfill_year,))
    return cursor.rowcount if cursor.rowcount is not None else 0


def generate_rows(count: int, year_min: int, year_max: int) -> list[tuple[str, float, int]]:
    rows: list[tuple[str, float, int]] = []
    for _ in range(count):
        month = random.choice(MONTHS)
        year = random.randint(year_min, year_max)
        revenue = round(random.uniform(2500.0, 250000.0), 2)
        rows.append((month, revenue, year))
    return rows


def insert_rows(conn: sqlite3.Connection, rows: list[tuple[str, float, int]]) -> int:
    if not rows:
        return 0
    conn.executemany(
        "INSERT INTO sales (month, revenue, year) VALUES (?, ?, ?)",
        rows,
    )
    return len(rows)


def parse_args() -> argparse.Namespace:
    current_year = datetime.now().year
    parser = argparse.ArgumentParser(
        description="Add year column to sales table (if needed) and insert random rows."
    )
    parser.add_argument("--db-path", default="sales.db", help="Path to SQLite database.")
    parser.add_argument("--rows", type=int, default=100, help="Number of random rows to insert.")
    parser.add_argument("--year-min", type=int, default=current_year - 5, help="Minimum random year.")
    parser.add_argument("--year-max", type=int, default=current_year, help="Maximum random year.")
    parser.add_argument(
        "--backfill-year",
        type=int,
        default=current_year,
        help="Year used to populate existing rows where year is NULL.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if args.rows < 0:
        raise ValueError("--rows must be >= 0")
    if args.year_min > args.year_max:
        raise ValueError("--year-min must be <= --year-max")

    db_path = Path(args.db_path)
    with sqlite3.connect(db_path) as conn:
        ensure_sales_table(conn)
        added_year_column = ensure_year_column(conn)
        backfilled = backfill_year(conn, args.backfill_year)
        rows = generate_rows(args.rows, args.year_min, args.year_max)
        inserted = insert_rows(conn, rows)
        conn.commit()

    print(f"Database: {db_path.resolve()}")
    print(f"Added year column: {'yes' if added_year_column else 'no'}")
    print(f"Backfilled existing rows with year={args.backfill_year}: {backfilled}")
    print(f"Inserted random rows: {inserted}")


if __name__ == "__main__":
    main()
