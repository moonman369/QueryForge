# QueryForge

QueryForge is a Natural Language to SQL app built with LangChain, OpenAI, SQLite, and Streamlit.

## Prerequisites

- Python 3.10+
- A local SQLite database file named `sales.db`
- OpenAI API key

## 1. Create `.env`

Copy `.env.example` to `.env` and set your API key:

```bash
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

## 2. Set up virtual environment and dependencies

### Mac/Linux

```bash
bash setup.sh
```

### Windows

```bat
setup.bat
```

## 3. Ensure `sales.db` exists

Expected schema:

```sql
CREATE TABLE sales (
    id INTEGER PRIMARY KEY,
    month TEXT,
    revenue FLOAT,
    year INTEGER
);
```

## 4. Add year column and seed random rows

Run this once to ensure `year` exists and insert 100 random rows:

```bash
python scripts/add_year_and_seed_sales.py
```

## 5. Start Streamlit

```bash
streamlit run run.py
```

## Notes

- QueryForge only allows `SELECT` queries.
- QueryForge blocks `INSERT`, `UPDATE`, `DELETE`, `DROP`, `ALTER`, `TRUNCATE`, and related unsafe statements.
- Only the `sales` table is permitted.
- SQL generation runs with temperature `0` for deterministic output.
