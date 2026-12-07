# CLAUDE.md

Portfolio project: an executive Power BI dashboard on AI tool adoption and ROI for a fictional company, "Northwind Logistics". All data is synthetic. See README.md for headline results.

## Pipeline
Run these from the repo root, in this order. Each step reads the previous step's output.
```bash
pip install -r requirements.txt        # pandas, numpy
python scripts/generate_data.py        # -> data/raw/, data/reference/
python scripts/validate_data.py        # -> data/clean/, outputs/validation_report.txt
python scripts/build_db.py             # -> ai_roi.db (gitignored), outputs/kpi_*.csv
```
There are no tests. To check a change, rerun the pipeline and compare `outputs/` with `git diff`. With seed 2026 unchanged, the outputs should not change.

## Key facts
- Seed `np.random.default_rng(2026)` makes every run reproducible. Changing the generator changes every number in README.md, `powerbi/dax_measures.md` ("Expected values") and the screenshot.
- Dimensions: 8 departments × 26 weeks (Mondays from 2026-04-06) = 208 clean rows. The use-case data covers the months 2026-04 to 2026-09.
- `generate_data.py` deliberately adds quality problems to the raw file: 4 NaNs, 2 impossible values (-3 and 999) and 6 duplicate rows. `validate_data.py` is meant to catch them. Keep the two scripts in sync.
- Imputation carries forward the department's previous week (ffill). A NaN in a department's first week would remain NaN and break `.astype(int)`.
- Assumptions: $30 per seat per month and $45 per hour. They are hardcoded in three places: `sql/kpi_queries.sql` (`params` table), `powerbi/dax_measures.md` and README.md. Change all three together.
- ROI = (hours_saved × 45) / (600 seats × 30 × months). The 6-month figure is 3.4x.

## Layout
- `scripts/`: Python pipeline (three short standalone scripts with no shared module)
- `sql/kpi_queries.sql`: all KPI logic. It creates 5 `kpi_*` tables. `build_db.py` exports the list of tables it names, so add new tables there as well.
- `outputs/`: generated CSVs that Power BI imports. They are committed.
- `powerbi/`: the binary `.pbix` file (edit it only in Power BI Desktop), DAX measures and the screenshot
- `docs/monthly_refresh.md`: the operational runbook

## Conventions
- Keep scripts compact and paths relative to `ROOT = Path(__file__).resolve().parents[1]`.
- Label results as synthetic in every user-facing text.
- When KPI values change, update README.md, the expected values in `dax_measures.md` and (manually) the dashboard screenshot.

## Known issues
- In the Power BI combo chart, value and cost sit on separate y-axes although `dax_measures.md` specifies one shared axis.
- Monthly totals depend on how many Mondays each month has (June and August have 5), so the month-to-month changes are partly calendar effects.
- The use-case bar chart displays only 4 of its 6 bars without scrolling.
