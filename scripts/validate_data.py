"""Monthly data-quality gate: checks the raw weekly usage file, cleans it, and writes a report."""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
raw = pd.read_csv(ROOT / "data/raw/weekly_usage_raw.csv")
dim = pd.read_csv(ROOT / "data/reference/dim_departments.csv")
report = [f"Rows received: {len(raw)}"]

# Check 1: duplicates on the natural key (week_start + department)
dupes = raw.duplicated(["week_start", "department"], keep="first").sum()
raw = raw.drop_duplicates(["week_start", "department"], keep="first")
report.append(f"Duplicate rows removed: {dupes}")

# Check 2: unknown departments (must exist in dim_departments)
unknown = ~raw.department.isin(dim.department)
report.append(f"Rows with unknown department: {int(unknown.sum())}")
raw = raw[~unknown]

# Check 3: out-of-range values (negative, or more active users than purchased seats)
raw = raw.merge(dim[["department", "seats"]], on="department")
oor = (raw.weekly_active_users < 0) | (raw.weekly_active_users > raw.seats)
report.append(f"Out-of-range weekly_active_users flagged: {int(oor.sum())}")
raw.loc[oor, "weekly_active_users"] = pd.NA

# Check 4: missing values -> carry forward the department's previous week (documented assumption)
nulls = raw.weekly_active_users.isna().sum()
raw = raw.sort_values(["department", "week_start"])
raw["weekly_active_users"] = raw.groupby("department").weekly_active_users.ffill()
report.append(f"Missing / invalid values imputed (previous-week carry-forward): {int(nulls)}")
raw["weekly_active_users"] = raw.weekly_active_users.astype(int)

# Check 5: completeness (8 departments x 26 weeks)
expected = dim.department.nunique() * raw.week_start.nunique()
report.append(f"Completeness: {len(raw)} of {expected} expected rows -> {'PASS' if len(raw) == expected else 'FAIL'}")

clean = raw.drop(columns="seats")[["week_start", "department", "weekly_active_users", "sessions"]]
clean.to_csv(ROOT / "data/clean/weekly_usage_clean.csv", index=False)
(ROOT / "outputs").mkdir(exist_ok=True)
(ROOT / "outputs/validation_report.txt").write_text("\n".join(report) + "\n")
print("\n".join(report))
