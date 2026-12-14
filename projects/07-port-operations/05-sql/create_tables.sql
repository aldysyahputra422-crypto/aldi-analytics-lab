-- Staging: one row per (period, economy, commercial_market) from the 1-to-1 joined UNCTADstat semester series.
CREATE TEMP TABLE stage (
    period_code              text NOT NULL,
    period_label             text NOT NULL,
    year_num                 smallint NOT NULL,
    semester_num             smallint NOT NULL,
    period_start             date NOT NULL,
    economy_code             text NOT NULL,
    economy_name             text NOT NULL,
    market_code              text NOT NULL,
    market_name              text NOT NULL,
    calls                    integer,
    calls_missing_status     text,
    median_days              numeric(8,4),
    median_days_missing_status text,
    avg_age_years            numeric(5,1),
    avg_size_gt              integer,
    avg_capacity_dwt         integer,
    avg_capacity_teu         integer,
    max_size_gt              integer,
    max_capacity_dwt         integer,
    max_capacity_teu         integer,
    PRIMARY KEY (period_code, economy_code, market_code)
) ON COMMIT DROP;

CREATE TEMP TABLE economy_region_ref (
    economy_code    text PRIMARY KEY,
    region_code     text NOT NULL,
    region_name     text NOT NULL,
    benchmark_group text NOT NULL
) ON COMMIT DROP;

CREATE TEMP TABLE market_segment_ref (
    market_code  text PRIMARY KEY,
    segment_code text NOT NULL,
    segment_name text NOT NULL
) ON COMMIT DROP;

-- 3NF operational model (7 tables)
CREATE TABLE region (
    region_code     char(3) PRIMARY KEY,
    region_name     text NOT NULL UNIQUE,
    benchmark_group text NOT NULL
);

CREATE TABLE economy (
    economy_code text PRIMARY KEY,
    economy_name text NOT NULL UNIQUE,
    region_code  char(3) NOT NULL REFERENCES region,
    is_world     boolean NOT NULL
);

CREATE TABLE cargo_segment (
    segment_code char(3) PRIMARY KEY,
    segment_name text NOT NULL UNIQUE
);

CREATE TABLE commercial_market (
    market_code  char(2) PRIMARY KEY,
    market_name  text NOT NULL UNIQUE,
    segment_code char(3) NOT NULL REFERENCES cargo_segment,
    is_all_ships boolean NOT NULL
);

CREATE TABLE period (
    period_code  char(7) PRIMARY KEY,
    period_label char(7) NOT NULL UNIQUE,
    year_num     smallint NOT NULL,
    semester_num smallint NOT NULL,
    period_start date NOT NULL UNIQUE,
    UNIQUE (year_num, semester_num)
);

CREATE TABLE missing_status (
    missing_status_id smallint PRIMARY KEY,
    status_label      text NOT NULL UNIQUE
);

CREATE TABLE port_call_observation (
    period_code            char(7) NOT NULL REFERENCES period,
    economy_code           text NOT NULL REFERENCES economy,
    market_code            char(2) NOT NULL REFERENCES commercial_market,
    calls                  integer,
    calls_missing_id       smallint REFERENCES missing_status,
    median_days            numeric(8,4),
    median_days_missing_id smallint REFERENCES missing_status,
    avg_age_years          numeric(5,1),
    avg_size_gt            integer,
    avg_capacity_dwt       integer,
    avg_capacity_teu       integer,
    max_size_gt            integer,
    max_capacity_dwt       integer,
    max_capacity_teu       integer,
    PRIMARY KEY (period_code, economy_code, market_code)
);

CREATE INDEX obs_economy_idx ON port_call_observation (economy_code);
CREATE INDEX obs_market_idx  ON port_call_observation (market_code);
CREATE INDEX obs_period_idx  ON port_call_observation (period_code);
