-- Populate the 3NF model deterministically from staging and reference tables.
INSERT INTO region
SELECT DISTINCT region_code, region_name, benchmark_group
FROM economy_region_ref
ORDER BY region_code;

INSERT INTO economy
SELECT DISTINCT s.economy_code, s.economy_name, r.region_code, (s.economy_code = '0000')
FROM stage s
JOIN economy_region_ref r USING (economy_code)
ORDER BY s.economy_code;

INSERT INTO cargo_segment
SELECT DISTINCT segment_code, segment_name
FROM market_segment_ref
ORDER BY segment_code;

INSERT INTO commercial_market
SELECT DISTINCT s.market_code, s.market_name, m.segment_code, (s.market_code = '00')
FROM stage s
JOIN market_segment_ref m USING (market_code)
ORDER BY s.market_code;

INSERT INTO period
SELECT DISTINCT period_code, period_label, year_num, semester_num, period_start
FROM stage
ORDER BY period_code;

INSERT INTO missing_status
SELECT row_number() OVER (ORDER BY status_label COLLATE "C"), status_label
FROM (
    SELECT calls_missing_status AS status_label FROM stage WHERE calls_missing_status IS NOT NULL
    UNION
    SELECT median_days_missing_status AS status_label FROM stage WHERE median_days_missing_status IS NOT NULL
) u;

INSERT INTO port_call_observation
SELECT s.period_code, s.economy_code, s.market_code,
       s.calls, cm.missing_status_id,
       s.median_days, dm.missing_status_id,
       s.avg_age_years, s.avg_size_gt, s.avg_capacity_dwt, s.avg_capacity_teu,
       s.max_size_gt, s.max_capacity_dwt, s.max_capacity_teu
FROM stage s
LEFT JOIN missing_status cm ON cm.status_label = s.calls_missing_status
LEFT JOIN missing_status dm ON dm.status_label = s.median_days_missing_status;
