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


def _extract_select_statement(text: str) -> str:
    stripped = _strip_sql_markdown(text)
    if not stripped:
        return ""

    # Remove common leading labels.
    stripped = re.sub(r"^\s*(?:SQL|Query|SQL Query)\s*:\s*", "", stripped, flags=re.IGNORECASE)

    select_match = re.search(r"\bSELECT\b", stripped, flags=re.IGNORECASE)
    if not select_match:
        return stripped

    candidate = stripped[select_match.start() :].strip()
    candidate = re.split(
        r"\b(?:SQLResult|Result|Answer|Explanation)\s*:",
        candidate,
        maxsplit=1,
        flags=re.IGNORECASE,
    )[0].strip()
    return candidate


def validate_sql_query(sql_query: str, allowed_table: str = "sales") -> str:
    sql = _extract_select_statement(sql_query)
    if not sql:
        raise SecurityError("Generated SQL is empty.")

    if ";" in sql:
        statements = [part.strip() for part in sql.split(";") if part.strip()]
        if len(statements) > 1:
            trailing = " ".join(statements[1:]).upper()
            if re.search(
                r"\b(SELECT|WITH|INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|ATTACH|DETACH|TRUNCATE|PRAGMA)\b",
                trailing,
            ):
                raise SecurityError("Multiple SQL statements are not allowed.")
        sql = statements[0] if statements else sql

    sql = sql.strip()
    upper_sql = sql.upper()

    if not upper_sql.startswith("SELECT"):
        raise SecurityError("Only SELECT statements are allowed.")

    for keyword in FORBIDDEN_KEYWORDS:
        if re.search(rf"\b{keyword}\b", upper_sql):
            raise SecurityError(f"Forbidden SQL keyword detected: {keyword}")

    tables = re.findall(
        r"\b(?:FROM|JOIN)\s+([`\"\[]?\w+[`\"\]]?(?:\.[`\"\[]?\w+[`\"\]]?)?)",
        sql,
        flags=re.IGNORECASE,
    )
    if not tables:
        raise SecurityError("Unable to identify table usage in SQL query.")

    normalized_tables = {table.strip('`"[]').split(".")[-1].strip('`"[]').lower() for table in tables}
    if normalized_tables != {allowed_table.lower()}:
        raise SecurityError(
            f"Only the '{allowed_table}' table is allowed. Found: {', '.join(sorted(normalized_tables))}"
        )

    return sql
