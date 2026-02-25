from __future__ import annotations

import re


class SecurityError(ValueError):
    """Raised when a generated SQL query violates security constraints."""


FORBIDDEN_KEYWORDS = {
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "TRUNCATE",
    "CREATE",
    "REPLACE",
    "ATTACH",
    "DETACH",
    "PRAGMA",
}


def _strip_sql_markdown(text: str) -> str:
    stripped = text.strip()

    block_match = re.search(r"```(?:sql)?\s*(.*?)```", stripped, flags=re.IGNORECASE | re.DOTALL)
    if block_match:
        stripped = block_match.group(1).strip()

    stripped = re.sub(r"^SQLQuery:\s*", "", stripped, flags=re.IGNORECASE)
    stripped = re.sub(r"\s*SQLResult:.*$", "", stripped, flags=re.IGNORECASE | re.DOTALL)

    return stripped.strip()


def validate_sql_query(sql_query: str, allowed_table: str = "sales") -> str:
    sql = _strip_sql_markdown(sql_query)
    if not sql:
        raise SecurityError("Generated SQL is empty.")

    sql = sql.rstrip(";").strip()
    upper_sql = sql.upper()

    if not upper_sql.startswith("SELECT"):
        raise SecurityError("Only SELECT statements are allowed.")

    if ";" in sql:
        raise SecurityError("Multiple SQL statements are not allowed.")

    for keyword in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{keyword}\b", upper_sql):
            raise SecurityError(f"Forbidden SQL keyword detected: {keyword}")

    tables = re.findall(r"\b(?:FROM|JOIN)\s+([`\"\[]?\w+[`\"\]]?)", sql, flags=re.IGNORECASE)
    if not tables:
        raise SecurityError("Unable to identify table usage in SQL query.")

    normalized_tables = {table.strip('`"[]').lower() for table in tables}
    if normalized_tables != {allowed_table.lower()}:
        raise SecurityError(
            f"Only the '{allowed_table}' table is allowed. Found: {', '.join(sorted(normalized_tables))}"
        )

    return sql
