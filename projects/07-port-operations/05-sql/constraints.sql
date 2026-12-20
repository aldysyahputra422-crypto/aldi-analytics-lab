-- Business and domain constraints on the 3NF model.
ALTER TABLE region
    ADD CHECK (length(trim(region_name)) > 0),
    ADD CHECK (length(trim(benchmark_group)) > 0);

ALTER TABLE economy
    ADD CHECK (economy_code ~ '^[0-9]{3,4}$'),
    ADD CHECK (length(trim(economy_name)) > 0),
    ADD CHECK ((economy_code = '0000') = is_world);

ALTER TABLE cargo_segment
    ADD CHECK (length(trim(segment_name)) > 0);

ALTER TABLE commercial_market
    ADD CHECK (market_code ~ '^[0-9]{2}$'),
    ADD CHECK (length(trim(market_name)) > 0),
    ADD CHECK ((market_code = '00') = is_all_ships);

ALTER TABLE period
    ADD CHECK (period_code ~ '^20[0-9]{2}S0[12]$'),
    ADD CHECK (year_num BETWEEN 2018 AND 2023),
    ADD CHECK (semester_num IN (1, 2)),
    ADD CHECK (period_start = make_date(year_num, CASE semester_num WHEN 1 THEN 1 ELSE 7 END, 1));

ALTER TABLE missing_status
    ADD CHECK (length(trim(status_label)) > 0);

ALTER TABLE port_call_observation
    ADD CHECK (calls IS NULL OR calls >= 0),
    ADD CHECK ((calls IS NULL) = (calls_missing_id IS NOT NULL)),
    ADD CHECK (median_days IS NULL OR median_days > 0),
    ADD CHECK ((median_days IS NULL) = (median_days_missing_id IS NOT NULL)),
    ADD CHECK (avg_age_years IS NULL OR avg_age_years >= 0),
    ADD CHECK (avg_size_gt IS NULL OR avg_size_gt > 0),
    ADD CHECK (avg_capacity_dwt IS NULL OR avg_capacity_dwt > 0),
    ADD CHECK (avg_capacity_teu IS NULL OR avg_capacity_teu > 0),
    ADD CHECK (max_size_gt IS NULL OR max_size_gt >= coalesce(avg_size_gt, 0)),
    ADD CHECK (max_capacity_dwt IS NULL OR max_capacity_dwt >= coalesce(avg_capacity_dwt, 0)),
    ADD CHECK (max_capacity_teu IS NULL OR max_capacity_teu >= coalesce(avg_capacity_teu, 0));
