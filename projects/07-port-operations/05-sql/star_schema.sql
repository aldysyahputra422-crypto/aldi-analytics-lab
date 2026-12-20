-- Dimensional layer for reporting. Grain of fact_port_call: one (period, economy, commercial_market) cell.
CREATE TABLE dim_period (
    period_key   integer PRIMARY KEY,
    period_code  char(7) NOT NULL UNIQUE,
    period_label char(7) NOT NULL UNIQUE,
    year_num     smallint NOT NULL,
    semester_num smallint NOT NULL,
    period_start date NOT NULL UNIQUE
);
INSERT INTO dim_period
SELECT year_num * 100 + semester_num, period_code, period_label, year_num, semester_num, period_start
FROM period
ORDER BY period_code;

CREATE TABLE dim_economy (
    economy_key     smallint PRIMARY KEY,
    economy_code    text NOT NULL UNIQUE,
    economy_name    text NOT NULL UNIQUE,
    region_name     text NOT NULL,
    benchmark_group text NOT NULL,
    is_world        boolean NOT NULL
);
INSERT INTO dim_economy
SELECT row_number() OVER (ORDER BY e.economy_code COLLATE "C"),
       e.economy_code, e.economy_name, r.region_name, r.benchmark_group, e.is_world
FROM economy e
JOIN region r USING (region_code);

CREATE TABLE dim_market (
    market_key   smallint PRIMARY KEY,
    market_code  char(2) NOT NULL UNIQUE,
    market_name  text NOT NULL UNIQUE,
    segment_name text NOT NULL,
    is_all_ships boolean NOT NULL
);
INSERT INTO dim_market
SELECT row_number() OVER (ORDER BY m.market_code COLLATE "C"),
       m.market_code, m.market_name, s.segment_name, m.is_all_ships
FROM commercial_market m
JOIN cargo_segment s USING (segment_code);

CREATE TABLE dim_missing_status (
    missing_status_key smallint PRIMARY KEY,
    status_label       text NOT NULL UNIQUE
);
INSERT INTO dim_missing_status VALUES (0, 'Reported');
INSERT INTO dim_missing_status
SELECT missing_status_id, status_label FROM missing_status ORDER BY missing_status_id;

CREATE TABLE fact_port_call (
    period_key              integer NOT NULL REFERENCES dim_period,
    economy_key             smallint NOT NULL REFERENCES dim_economy,
    market_key              smallint NOT NULL REFERENCES dim_market,
    calls_missing_key       smallint NOT NULL REFERENCES dim_missing_status,
    median_days_missing_key smallint NOT NULL REFERENCES dim_missing_status,
    calls                   integer CHECK (calls IS NULL OR calls >= 0),
    calls_prev_year         integer CHECK (calls_prev_year IS NULL OR calls_prev_year >= 0),
    calls_yoy_pct           numeric(9,4),
    median_days             numeric(8,4) CHECK (median_days IS NULL OR median_days > 0),
    median_hours            numeric(8,2) CHECK (median_hours IS NULL OR median_hours > 0),
    avg_age_years           numeric(5,1) CHECK (avg_age_years IS NULL OR avg_age_years >= 0),
    avg_size_gt             integer CHECK (avg_size_gt IS NULL OR avg_size_gt > 0),
    avg_capacity_dwt        integer CHECK (avg_capacity_dwt IS NULL OR avg_capacity_dwt > 0),
    avg_capacity_teu        integer CHECK (avg_capacity_teu IS NULL OR avg_capacity_teu > 0),
    max_size_gt             integer CHECK (max_size_gt IS NULL OR max_size_gt > 0),
    max_capacity_dwt        integer CHECK (max_capacity_dwt IS NULL OR max_capacity_dwt > 0),
    max_capacity_teu        integer CHECK (max_capacity_teu IS NULL OR max_capacity_teu > 0),
    is_world_flag           smallint NOT NULL CHECK (is_world_flag IN (0, 1)),
    is_all_ships_flag       smallint NOT NULL CHECK (is_all_ships_flag IN (0, 1)),
    is_indonesia_flag       smallint NOT NULL CHECK (is_indonesia_flag IN (0, 1)),
    has_calls_flag          smallint NOT NULL CHECK (has_calls_flag IN (0, 1)),
    has_median_days_flag    smallint NOT NULL CHECK (has_median_days_flag IN (0, 1)),
    PRIMARY KEY (period_key, economy_key, market_key),
    CHECK ((calls IS NOT NULL) = (has_calls_flag = 1)),
    CHECK ((median_days IS NOT NULL) = (has_median_days_flag = 1)),
    CHECK ((median_days IS NULL) = (median_hours IS NULL))
);

INSERT INTO fact_port_call
SELECT dp.period_key,
       de.economy_key,
       dm.market_key,
       coalesce(o.calls_missing_id, 0),
       coalesce(o.median_days_missing_id, 0),
       o.calls,
       prev.calls AS calls_prev_year,
       CASE WHEN o.calls IS NOT NULL AND prev.calls IS NOT NULL AND prev.calls > 0
            THEN round((o.calls::numeric / prev.calls::numeric) - 1, 4)
            ELSE NULL END AS calls_yoy_pct,
       o.median_days,
       CASE WHEN o.median_days IS NOT NULL THEN round(o.median_days * 24, 2) ELSE NULL END AS median_hours,
       o.avg_age_years,
       o.avg_size_gt,
       o.avg_capacity_dwt,
       o.avg_capacity_teu,
       o.max_size_gt,
       o.max_capacity_dwt,
       o.max_capacity_teu,
       de.is_world::int,
       dm.is_all_ships::int,
       (de.economy_code = '360')::int,
       (o.calls IS NOT NULL)::int,
       (o.median_days IS NOT NULL)::int
FROM port_call_observation o
JOIN period p USING (period_code)
JOIN dim_period dp USING (period_code)
JOIN dim_economy de USING (economy_code)
JOIN dim_market dm USING (market_code)
LEFT JOIN period pp ON pp.year_num = p.year_num - 1 AND pp.semester_num = p.semester_num
LEFT JOIN port_call_observation prev
       ON prev.period_code = pp.period_code
      AND prev.economy_code = o.economy_code
      AND prev.market_code = o.market_code;

CREATE INDEX fact_economy_idx ON fact_port_call (economy_key);
CREATE INDEX fact_market_idx  ON fact_port_call (market_key);
