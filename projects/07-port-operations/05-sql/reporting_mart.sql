-- One row per (period, economy, commercial_market), denormalized from the star for Google Sheets and Looker Studio.
CREATE VIEW reporting_mart AS
SELECT dp.period_code,
       dp.period_label,
       dp.year_num,
       dp.semester_num,
       dp.period_start,
       de.economy_code,
       de.economy_name,
       de.region_name,
       de.benchmark_group,
       dm.market_code,
       dm.market_name,
       dm.segment_name,
       f.calls,
       f.calls_prev_year,
       f.calls_yoy_pct,
       f.median_days,
       f.median_hours,
       f.avg_age_years,
       f.avg_size_gt,
       f.avg_capacity_dwt,
       f.avg_capacity_teu,
       f.max_size_gt,
       f.max_capacity_dwt,
       f.max_capacity_teu,
       cm.status_label AS calls_status,
       mm.status_label AS median_days_status,
       f.is_world_flag,
       f.is_all_ships_flag,
       f.is_indonesia_flag,
       f.has_calls_flag,
       f.has_median_days_flag
FROM fact_port_call f
JOIN dim_period dp USING (period_key)
JOIN dim_economy de USING (economy_key)
JOIN dim_market dm USING (market_key)
JOIN dim_missing_status cm ON cm.missing_status_key = f.calls_missing_key
JOIN dim_missing_status mm ON mm.missing_status_key = f.median_days_missing_key;
