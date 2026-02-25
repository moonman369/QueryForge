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
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&display=swap');

            :root {
                --bg-0: #070b14;
                --bg-1: #0d1524;
                --accent-0: #20d3b6;
                --accent-1: #4aa5ff;
                --text-main: #ecf4ff;
                --text-soft: #9ab0c9;
                --glass-bg: rgba(15, 24, 40, 0.58);
                --glass-border: rgba(135, 168, 206, 0.24);
            }

            .stApp {
                color: var(--text-main);
                font-family: "Space Grotesk", "Segoe UI", sans-serif;
                background:
                    radial-gradient(900px 500px at 12% -10%, rgba(74, 165, 255, 0.22), transparent 65%),
                    radial-gradient(850px 550px at 100% 0%, rgba(32, 211, 182, 0.18), transparent 58%),
                    linear-gradient(165deg, var(--bg-0) 0%, var(--bg-1) 48%, #0a1220 100%);
            }

            .stApp [data-testid="stHeader"] {
                background: rgba(3, 7, 14, 0.45);
                border-bottom: 1px solid rgba(120, 150, 188, 0.18);
                backdrop-filter: blur(8px);
            }

            .stApp [data-testid="stMainBlockContainer"] {
                max-width: 1120px;
                padding-top: 2.2rem;
                padding-bottom: 2rem;
            }

            .stApp h1 {
                font-weight: 700;
                letter-spacing: 0.2px;
                color: var(--text-main);
            }

            .stApp h2, .stApp h3 {
                color: #dbeafe;
                letter-spacing: 0.15px;
            }

            .stApp [data-testid="stTextInputRootElement"] > div > div,
            .stApp [data-testid="stCodeBlock"],
            .stApp [data-testid="stDataFrame"],
            .stApp [data-testid="stAlertContainer"] > div {
                background: var(--glass-bg);
                border: 1px solid var(--glass-border);
                backdrop-filter: blur(16px);
                border-radius: 14px;
                box-shadow: 0 18px 38px rgba(0, 0, 0, 0.26);
            }

            .stApp [data-testid="stTextInputRootElement"] input {
                color: var(--text-main);
                font-size: 1rem;
            }

            .stApp [data-testid="stTextInputRootElement"] input::placeholder {
                color: var(--text-soft);
            }

            .stApp .stButton > button {
                border: 1px solid rgba(140, 195, 255, 0.35);
                border-radius: 12px;
                color: #f8fbff;
                font-weight: 600;
                letter-spacing: 0.2px;
                padding: 0.56rem 1rem;
                background:
                    linear-gradient(140deg, rgba(74, 165, 255, 0.35), rgba(32, 211, 182, 0.28));
                box-shadow: 0 8px 24px rgba(32, 130, 200, 0.24);
                transition: transform 140ms ease, box-shadow 140ms ease, border-color 140ms ease;
            }

            .stApp .stButton > button:hover {
                transform: translateY(-1px);
                border-color: rgba(164, 216, 255, 0.66);
                box-shadow: 0 14px 30px rgba(32, 130, 200, 0.3);
            }

            .stApp .stButton > button:focus {
                outline: none;
                box-shadow: 0 0 0 0.18rem rgba(74, 165, 255, 0.24);
            }

            .stApp pre, .stApp code {
                font-family: "JetBrains Mono", "Consolas", monospace;
            }

            .stApp hr {
                border-color: rgba(144, 174, 209, 0.22);
            }
        </style>
        """,
        unsafe_allow_html=True,
    )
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
