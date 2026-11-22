# AI Adoption & ROI Dashboard

An executive KPI dashboard that tracks how a company's AI tool rollout is being adopted and what return it delivers. It is built on a **synthetic dataset** for a fictional company ("Northwind Logistics"); no real company data is used.

**Stack:** Python (pandas), SQL (SQLite), Power BI

## Headline results (synthetic data)
| KPI | Value |
|---|---|
| Employees / AI seats | 1,180 / 600 |
| Weekly active users, week 1 → week 26 | 68 → 472 |
| Seat utilization (week 26) | 78.7% |
| Adoption by department | Engineering 89%, Marketing 89%, Customer Support 88%, Sales 76%, HR 71%, Finance 60%, Legal 60%, Operations 45% |
| Hours saved (6 months) | 8,104 |
| Estimated value of time saved | $365K |
| License cost (6 months) | $108K |
| ROI | 3.4x |
| Top use cases by hours saved | Data analysis & reporting (2,007), Code assistance & review (1,797) |

**Takeaway:** adoption is strong in Engineering, Marketing, and Support but lags in Operations (45%) and Legal/Finance (60%), where seats are underused. Targeted enablement there is the biggest lever.

![Dashboard](powerbi/dashboard_screenshot.png)

## Assumptions
- License cost: **$30 per seat per month**
- Loaded employee cost: **$45 per hour**
- Hours saved = tasks completed x average minutes saved per task, by use case
- All figures are simulated and seeded (`np.random.default_rng(2026)`), so results are reproducible

## Project structure
```
data/raw/            raw weekly usage file (includes deliberate quality issues)
data/reference/      departments (seats, employees) and monthly use-case data
data/clean/          output of the validation step
scripts/             generate_data.py, validate_data.py, build_db.py
sql/kpi_queries.sql  KPI logic (adoption, ROI, hours saved)
outputs/             KPI tables (CSV) that Power BI reads + validation report
powerbi/             DAX measures and dashboard screenshot
docs/                monthly refresh process
```

## How to run
```bash
pip install -r requirements.txt
python scripts/generate_data.py   # creates raw + reference data
python scripts/validate_data.py   # data-quality checks -> data/clean + outputs/validation_report.txt
python scripts/build_db.py        # loads SQLite, runs sql/kpi_queries.sql, exports outputs/*.csv
```
Then open Power BI, import the CSVs in `outputs/`, and apply the measures in `powerbi/dax_measures.md`.

## Data quality checks
The monthly validation script checks for duplicate rows, unknown departments, out-of-range values (negative, or more active users than seats), missing values, and completeness. On the included raw file it removes 6 duplicates, flags 2 impossible values, imputes 6 missing/invalid values, and passes the completeness check (208 of 208 rows). See [docs/monthly_refresh.md](docs/monthly_refresh.md).

## Limitations
The data is synthetic, and the ROI depends on the stated time-saved and cost assumptions. A real deployment would replace `use_case_monthly` with measured task data or survey estimates.
