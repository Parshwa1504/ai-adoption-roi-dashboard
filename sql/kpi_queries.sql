-- Assumptions (documented in README): $30 per seat per month license, $45 per hour loaded employee cost.
DROP TABLE IF EXISTS params;
CREATE TABLE params AS SELECT 30.0 AS license_per_seat_month, 45.0 AS hourly_cost;

-- 1) Weekly adoption trend (company level)
DROP TABLE IF EXISTS kpi_weekly_trend;
CREATE TABLE kpi_weekly_trend AS
SELECT u.week_start,
       SUM(u.weekly_active_users) AS weekly_active_users,
       (SELECT SUM(seats) FROM dim_departments) AS seats,
       ROUND(100.0 * SUM(u.weekly_active_users) / (SELECT SUM(seats) FROM dim_departments), 1) AS seat_utilization_pct
FROM weekly_usage u GROUP BY u.week_start ORDER BY u.week_start;

-- 2) Adoption by department, latest week
DROP TABLE IF EXISTS kpi_dept_adoption;
CREATE TABLE kpi_dept_adoption AS
SELECT d.department, d.employees, d.seats, u.weekly_active_users,
       ROUND(100.0 * u.weekly_active_users / d.seats, 1) AS adoption_pct
FROM weekly_usage u JOIN dim_departments d USING (department)
WHERE u.week_start = (SELECT MAX(week_start) FROM weekly_usage)
ORDER BY adoption_pct DESC;

-- 3) Hours saved by use case
DROP TABLE IF EXISTS kpi_use_case_hours;
CREATE TABLE kpi_use_case_hours AS
SELECT use_case, ROUND(SUM(hours_saved)) AS hours_saved
FROM use_case_monthly GROUP BY use_case ORDER BY hours_saved DESC;

-- 4) Monthly ROI: value of hours saved vs license cost
DROP TABLE IF EXISTS kpi_monthly_roi;
CREATE TABLE kpi_monthly_roi AS
SELECT m.month,
       ROUND(SUM(m.hours_saved)) AS hours_saved,
       ROUND(SUM(m.hours_saved) * p.hourly_cost) AS value_saved_usd,
       (SELECT SUM(seats) FROM dim_departments) * p.license_per_seat_month AS license_cost_usd,
       ROUND(SUM(m.hours_saved) * p.hourly_cost / ((SELECT SUM(seats) FROM dim_departments) * p.license_per_seat_month), 2) AS roi_multiple
FROM use_case_monthly m, params p GROUP BY m.month ORDER BY m.month;

-- 5) Hours saved by department
DROP TABLE IF EXISTS kpi_dept_hours;
CREATE TABLE kpi_dept_hours AS
SELECT department, ROUND(SUM(hours_saved)) AS hours_saved
FROM use_case_monthly GROUP BY department ORDER BY hours_saved DESC;
