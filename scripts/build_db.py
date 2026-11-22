"""Load cleaned data into SQLite, run kpi_queries.sql, and export KPI tables as CSVs for Power BI."""
from pathlib import Path
import sqlite3, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
con = sqlite3.connect(ROOT / "ai_roi.db")
pd.read_csv(ROOT / "data/clean/weekly_usage_clean.csv").to_sql("weekly_usage", con, if_exists="replace", index=False)
pd.read_csv(ROOT / "data/reference/dim_departments.csv").to_sql("dim_departments", con, if_exists="replace", index=False)
pd.read_csv(ROOT / "data/reference/use_case_monthly.csv").to_sql("use_case_monthly", con, if_exists="replace", index=False)
con.executescript((ROOT / "sql/kpi_queries.sql").read_text())
for t in ["kpi_weekly_trend", "kpi_dept_adoption", "kpi_use_case_hours", "kpi_monthly_roi", "kpi_dept_hours"]:
    df = pd.read_sql(f"SELECT * FROM {t}", con)
    df.to_csv(ROOT / f"outputs/{t}.csv", index=False)
    print(f"{t}: {len(df)} rows")
con.close()
