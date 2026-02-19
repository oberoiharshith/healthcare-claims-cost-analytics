"""Run the DuckDB SQL pipeline and export outputs.

- Executes SQL scripts in order:
  1) sql/staging_claims.sql
  2) sql/mart_episode_cost.sql
  3) sql/mart_provider_cost.sql
  4) sql/analysis_variation.sql

- Exports:
  - marts to data/exports/*.csv
"""

from __future__ import annotations

import os
import duckdb
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "claims.duckdb")
EXPORT_DIR = os.path.join(DATA_DIR, "exports")

SQL_DIR = os.path.join(BASE_DIR, "sql")
SQL_ORDER = [
    "staging_claims.sql",
    "mart_episode_cost.sql",
    "mart_provider_cost.sql",
    "analysis_variation.sql",
]

EXPORT_TABLES = [
    "mart_episode_cost",
    "mart_provider_cost",
    "provider_lbp_imaging_variation",
]

def read_sql(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def main() -> None:
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"DuckDB not found at {DB_PATH}. Run: python -m src.generate_synthetic_claims")

    os.makedirs(EXPORT_DIR, exist_ok=True)
    con = duckdb.connect(DB_PATH)

    for fname in SQL_ORDER:
        sql_path = os.path.join(SQL_DIR, fname)
        con.execute(read_sql(sql_path))
        print(f"Executed: {fname}")

    for table in EXPORT_TABLES:
        df = con.execute(f"SELECT * FROM {table}").df()
        out = os.path.join(EXPORT_DIR, f"{table}.csv")
        df.to_csv(out, index=False)
        print(f"Exported: {out}")

    # Small summary for quick review
    top = con.execute(
        """
        SELECT provider_npi, provider_name, specialty, cost_per_patient, variance_vs_benchmark
        FROM provider_lbp_imaging_variation
        ORDER BY variance_vs_benchmark DESC
        LIMIT 15
        """
    ).df()
    top_path = os.path.join(EXPORT_DIR, "top_variance_providers.csv")
    top.to_csv(top_path, index=False)
    print(f"Exported: {top_path}")

    con.close()
    print("Done.")

if __name__ == "__main__":
    main()
