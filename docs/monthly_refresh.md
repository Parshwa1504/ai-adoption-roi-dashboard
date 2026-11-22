# Monthly Refresh Process

Run on the first business day of each month, after the AI tool vendor's usage export is available.

1. **Load.** Save the new weekly usage export to `data/raw/weekly_usage_raw.csv` (columns: week_start, department, weekly_active_users, sessions). Update `data/reference/dim_departments.csv` if seat counts changed, and add the month's use-case rows to `use_case_monthly.csv`.
2. **Validate.** Run `python scripts/validate_data.py`. It removes duplicate rows, rejects unknown departments, flags out-of-range values (negative, or above seats), imputes missing values from the prior week, and checks completeness (departments x weeks).
3. **Review the report.** Open `outputs/validation_report.txt`. If the completeness check fails, or more than 5% of rows were imputed, stop and ask the data owner for a corrected export before publishing.
4. **Rebuild KPIs.** Run `python scripts/build_db.py` to refresh the SQLite tables and the CSVs in `outputs/`.
5. **Refresh the dashboard.** Open the Power BI file, click Refresh, and confirm the headline cards (weekly active users, seat utilization, hours saved, ROI) match the KPI CSVs.
6. **Publish.** Export a PDF snapshot and send it to the AI COE and department leads with a two-line summary of what changed (adoption movement, lagging departments).
