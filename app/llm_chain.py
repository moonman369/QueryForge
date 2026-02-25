from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

try:
    from langchain.chains import create_sql_query_chain
except ModuleNotFoundError:
    from langchain_classic.chains.sql_database.query import create_sql_query_chain
from langchain_community.agent_toolkits import create_sql_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.config import get_settings
from app.database import execute_select_query, get_sql_database
from app.security import SecurityError, validate_sql_query


@dataclass
class QueryResult:
    sql: str
    rows: list[dict[str, Any]]
    summary: str


class QueryForgeService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.database = get_sql_database(self.settings)
        self.llm = ChatOpenAI(
            model=self.settings.openai_model,
            temperature=0,
            api_key=self.settings.openai_api_key,
        )
        self.sql_query_chain = create_sql_query_chain(self.llm, self.database)

        # Required by project spec; also used as fallback SQL generation path.
        try:
            self.sql_agent = create_sql_agent(
                llm=self.llm,
                db=self.database,
                verbose=False,
            )
        except Exception:
            self.sql_agent = None

    def _looks_like_sql(self, text: str) -> bool:
        normalized = text.strip()
        return bool(
            normalized
            and re.search(r"\bSELECT\b", normalized, flags=re.IGNORECASE)
            and re.search(r"\bFROM\b", normalized, flags=re.IGNORECASE)
        )

    def _extract_sql(self, raw_output: Any) -> str:
        if isinstance(raw_output, str):
            return raw_output

        if isinstance(raw_output, dict):
            for key in ("sql", "result", "output", "query"):
                value = raw_output.get(key)
                if isinstance(value, str) and self._looks_like_sql(value):
                    return value

            for value in raw_output.values():
                if isinstance(value, str) and self._looks_like_sql(value):
                    return value

            for key in ("output", "result", "sql", "query"):
                value = raw_output.get(key)
                if isinstance(value, str) and value.strip():
                    return value

        return str(raw_output)

    def generate_sql(self, question: str) -> str:
        if not question.strip():
            raise ValueError("Question cannot be empty.")

        chain_output = self.sql_query_chain.invoke({"question": question})
        sql_candidate = self._extract_sql(chain_output)

        try:
            return validate_sql_query(sql_candidate, allowed_table=self.settings.allowed_table)
        except SecurityError:
            if self.sql_agent is None:
                raise

            fallback_prompt = (
                "Return only a single SQL SELECT statement that answers the question. "
                "Use only the sales table. Do not include markdown or explanations.\n\n"
                f"Question: {question}"
            )
            agent_output = self.sql_agent.invoke({"input": fallback_prompt})
            fallback_sql = self._extract_sql(agent_output)
            return validate_sql_query(fallback_sql, allowed_table=self.settings.allowed_table)

    def summarize_results(self, question: str, sql: str, rows: list[dict[str, Any]]) -> str:
        if not rows:
            return "The query ran successfully but returned no rows."

        preview_rows = rows[:25]
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a concise analytics assistant. Explain SQL results in clear business language.",
                ),
                (
                    "human",
                    "Question: {question}\n"
                    "SQL: {sql}\n"
                    "Rows (JSON): {rows_json}\n"
                    "Write a brief explanation in 2-4 sentences.",
                ),
            ]
        )

        response = self.llm.invoke(
            prompt.format_messages(
                question=question,
                sql=sql,
                rows_json=json.dumps(preview_rows, default=str),
            )
        )

        content = getattr(response, "content", "")
        if isinstance(content, str) and content.strip():
            return content.strip()

        return "Query executed successfully."

    def run_query(self, question: str) -> QueryResult:
        sql = self.generate_sql(question)
        rows = execute_select_query(sql, self.settings)
        summary = self.summarize_results(question, sql, rows)
        return QueryResult(sql=sql, rows=rows, summary=summary)
