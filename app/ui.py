from __future__ import annotations

import streamlit as st

from app.database import DatabaseError
from app.llm_chain import QueryForgeService
from app.security import SecurityError


@st.cache_resource(show_spinner=False)
def get_service() -> QueryForgeService:
    return QueryForgeService()


def main() -> None:
    st.set_page_config(page_title="QueryForge", page_icon="\U0001F525", layout="wide")
    st.title("QueryForge \U0001F525")

    question = st.text_input("Ask a question about sales data", placeholder="Example: What was the highest revenue month?")

    if st.button("Run Query", type="primary"):
        if not question.strip():
            st.warning("Please enter a natural language question.")
            return

        try:
            with st.spinner("Generating SQL and querying database..."):
                service = get_service()
                result = service.run_query(question)

            st.subheader("Generated SQL")
            st.code(result.sql, language="sql")

            st.subheader("Query Results")
            if result.rows:
                st.dataframe(result.rows, use_container_width=True)
            else:
                st.info("No rows returned.")

            st.subheader("Natural Language Explanation")
            st.write(result.summary)

        except SecurityError as exc:
            st.error(f"Security validation failed: {exc}")
        except (DatabaseError, ValueError) as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error(f"Unexpected error: {exc}")


if __name__ == "__main__":
    main()
