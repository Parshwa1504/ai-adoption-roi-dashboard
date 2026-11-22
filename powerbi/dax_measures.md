# Power BI Setup and DAX Measures

Dashboard file: `AI_ROI_Dashboard.pbix` (this folder). Screenshot: `dashboard_screenshot.png`.

## 1. Import (Home > Get data > Text/CSV)
From `outputs/`: `kpi_weekly_trend.csv`, `kpi_dept_adoption.csv`, `kpi_use_case_hours.csv`, `kpi_monthly_roi.csv`, `kpi_dept_hours.csv`
From `data/reference/`: `dim_departments.csv`, `use_case_monthly.csv`
Confirm `week_start` is a Date type.

## 2. Measures (Modeling > New measure)
```DAX
Total Seats = SUM ( dim_departments[seats] )

Weekly Active Users (Latest) =
VAR LatestWk = MAX ( kpi_weekly_trend[week_start] )
RETURN
    CALCULATE (
        SUM ( kpi_weekly_trend[weekly_active_users] ),
        kpi_weekly_trend[week_start] = LatestWk
    )

Seat Utilization % = DIVIDE ( [Weekly Active Users (Latest)], [Total Seats] )

Hours Saved = SUM ( use_case_monthly[hours_saved] )

Value Saved ($) = [Hours Saved] * 45

License Cost ($) = [Total Seats] * 30 * DISTINCTCOUNT ( use_case_monthly[month] )

ROI Multiple = DIVIDE ( [Value Saved ($)], [License Cost ($)] )
```
Expected values: Weekly Active Users 472, Seat Utilization 78.7%, Hours Saved 8,104, Value Saved $364,677, License Cost $108,000, ROI Multiple 3.4.

## 3. Page layout
- **Title:** "AI Adoption & ROI | Northwind Logistics (synthetic data)"
- **Cards:** Weekly Active Users (Latest), Seat Utilization %, Hours Saved, ROI Multiple
- **Line chart:** `kpi_weekly_trend` week_start vs weekly_active_users
- **Bar chart:** `kpi_dept_adoption` department vs adoption_pct, sorted descending
- **Combo chart:** `kpi_monthly_roi` month, with value_saved_usd (columns) and license_cost_usd (line) on the same axis
- **Bar chart:** `kpi_use_case_hours` use_case vs hours_saved, sorted descending
- **Footer:** "Assumptions: $30/seat/month license, $45/hour loaded employee cost. All data is synthetic."
