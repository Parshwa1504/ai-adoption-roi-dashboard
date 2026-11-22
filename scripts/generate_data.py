"""Generate the synthetic dataset for the AI Adoption & ROI Dashboard.
Fictional company: Northwind Logistics. Seeded, so every run reproduces identical files."""
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]
rng = np.random.default_rng(2026)

DEPTS = {  # department: (employees, AI seats, target adoption at week 26)
    "Customer Support": (240, 150, 0.86), "Sales": (180, 110, 0.74), "Marketing": (90, 70, 0.88),
    "Finance": (110, 60, 0.62), "HR": (60, 35, 0.70), "Engineering": (260, 120, 0.91),
    "Operations": (200, 40, 0.48), "Legal": (40, 15, 0.55)}
USE_CASES = {  # use case: (minutes saved per task, share of sessions)
    "Drafting emails & documents": (14, .26), "Meeting & call summaries": (22, .18),
    "Data analysis & reporting": (38, .14), "Code assistance & review": (30, .16),
    "Research & knowledge search": (18, .16), "Ticket & case triage": (9, .10)}

dim = pd.DataFrame([(d, e, s) for d, (e, s, _) in DEPTS.items()], columns=["department", "employees", "seats"])
dim.to_csv(ROOT / "data/reference/dim_departments.csv", index=False)

weeks = pd.date_range("2026-04-06", periods=26, freq="W-MON")
rows = []
for d, (e, s, tgt) in DEPTS.items():
    for i, w in enumerate(weeks):
        ramp = 1 / (1 + np.exp(-(i - 7) / 4))  # S-curve rollout
        rate = np.clip(tgt * ramp + rng.normal(0, 0.02), 0.05, 0.97)
        wau = int(round(s * rate))
        rows.append((w.date(), d, wau, int(wau * rng.normal(11, 1.2))))
usage = pd.DataFrame(rows, columns=["week_start", "department", "weekly_active_users", "sessions"])

mrows = []
for m in pd.period_range("2026-04", "2026-09", freq="M"):
    mw = usage[pd.to_datetime(usage.week_start).dt.to_period("M") == m]
    for d in DEPTS:
        sess = mw[mw.department == d].sessions.sum()
        for uc, (mins, share) in USE_CASES.items():
            mrows.append((str(m), d, uc, int(sess * share * 0.24 * rng.normal(1, .04)), mins))
uc_df = pd.DataFrame(mrows, columns=["month", "department", "use_case", "tasks_completed", "avg_minutes_saved_per_task"])
uc_df["hours_saved"] = (uc_df.tasks_completed * uc_df.avg_minutes_saved_per_task / 60).round(1)
uc_df.to_csv(ROOT / "data/reference/use_case_monthly.csv", index=False)

# Raw file = clean data + deliberate quality problems for the validation step to catch
raw = usage.copy().reset_index(drop=True)
bad = raw[(pd.to_datetime(raw.week_start) >= "2026-05-04") & (pd.to_datetime(raw.week_start) <= "2026-06-08")]
pick = bad.sample(10, random_state=7).index.tolist()
raw.loc[pick[:4], "weekly_active_users"] = np.nan                      # 4 missing values
raw.loc[pick[4:6], "weekly_active_users"] = [-3, 999]                  # 2 impossible values
raw = pd.concat([raw, raw.loc[pick[6:10]], raw.sample(2, random_state=3)], ignore_index=True)  # 6 duplicate rows
raw.to_csv(ROOT / "data/raw/weekly_usage_raw.csv", index=False)
print("raw rows:", len(raw), "| clean target rows:", len(usage))
