-- Dimensional layer for reporting (SIMULASI, seed 202603).
-- Grain of fact_daily_sale: one SKU-day (1,680 rows = 20 SKUs x 84 days).
CREATE TABLE dim_date (
    date_key     integer PRIMARY KEY,
    full_date    date NOT NULL UNIQUE,
    week_start   date NOT NULL,
    week_number  smallint NOT NULL,
    month_start  date NOT NULL,
    iso_weekday  smallint NOT NULL,
    weekday_name text NOT NULL,
    is_weekend   boolean NOT NULL
);

INSERT INTO dim_date
SELECT to_char(d::date, 'YYYYMMDD')::int,
       d::date,
       date_trunc('week', d)::date,
       ((d::date - DATE '2026-01-05') / 7 + 1)::smallint,
       date_trunc('month', d)::date,
       extract(isodow FROM d)::smallint,
       CASE extract(isodow FROM d)::int
           WHEN 1 THEN 'Senin' WHEN 2 THEN 'Selasa' WHEN 3 THEN 'Rabu'
           WHEN 4 THEN 'Kamis' WHEN 5 THEN 'Jumat' WHEN 6 THEN 'Sabtu' ELSE 'Minggu'
       END,
       extract(isodow FROM d) IN (6, 7)
FROM generate_series(DATE '2026-01-05', DATE '2026-03-29', INTERVAL '1 day') AS g(d);

CREATE TABLE dim_sku (
    sku_key          smallint PRIMARY KEY,
    sku_code         text NOT NULL UNIQUE,
    sku_name         text NOT NULL,
    brand_name       text NOT NULL,
    category_name    text NOT NULL,
    list_price       integer NOT NULL,
    cost             integer NOT NULL,
    base_unit_margin integer NOT NULL,
    base_margin_pct  numeric(5,4) NOT NULL,
    margin_tier      text NOT NULL
);

INSERT INTO dim_sku
SELECT row_number() OVER (ORDER BY s.sku_code COLLATE "C")::smallint,
       s.sku_code,
       s.sku_name,
       b.brand_name,
       c.category_name,
       s.list_price,
       s.cost,
       s.list_price - s.cost,
       round((s.list_price - s.cost)::numeric / s.list_price, 4),
       CASE
           WHEN (s.list_price - s.cost)::numeric / s.list_price < 0.20 THEN 'Margin rendah (<20%)'
           WHEN (s.list_price - s.cost)::numeric / s.list_price < 0.32 THEN 'Margin sedang (20-32%)'
           ELSE 'Margin tinggi (>=32%)'
       END
FROM sku s
JOIN brand b USING (brand_id)
JOIN category c USING (category_id);

CREATE TABLE dim_promo (
    promo_key     smallint PRIMARY KEY,
    promo_id      text UNIQUE,
    promo_name    text NOT NULL,
    mechanic_name text NOT NULL,
    discount_rate numeric(4,2) NOT NULL,
    is_promo      boolean NOT NULL
);

INSERT INTO dim_promo VALUES (0, NULL, 'Hari tanpa promo', 'Regular (0%)', 0.00, false);
INSERT INTO dim_promo
SELECT row_number() OVER (ORDER BY pc.promo_id COLLATE "C")::smallint,
       pc.promo_id,
       pc.promo_name,
       pm.mechanic_name,
       pm.discount_rate,
       true
FROM promo_campaign pc
JOIN promo_mechanic pm USING (mechanic_id);

CREATE TABLE fact_daily_sale (
    sale_id                integer PRIMARY KEY,
    date_key               integer NOT NULL REFERENCES dim_date,
    sku_key                smallint NOT NULL REFERENCES dim_sku,
    promo_key              smallint NOT NULL REFERENCES dim_promo,
    units                  smallint NOT NULL CHECK (units BETWEEN 0 AND 150),
    list_price             integer NOT NULL CHECK (list_price > 0),
    cost                   integer NOT NULL CHECK (cost > 0),
    discount_rate          numeric(4,2) NOT NULL CHECK (discount_rate IN (0.00, 0.10, 0.20)),
    net_price              integer NOT NULL CHECK (net_price > 0),
    unit_margin            integer NOT NULL,
    gross_revenue          bigint NOT NULL CHECK (gross_revenue >= 0),
    discount_value         bigint NOT NULL CHECK (discount_value >= 0),
    net_revenue            bigint NOT NULL CHECK (net_revenue >= 0),
    cogs                   bigint NOT NULL CHECK (cogs >= 0),
    gross_margin           bigint NOT NULL,
    baseline_units         numeric(8,2) NOT NULL CHECK (baseline_units >= 0),
    baseline_margin        bigint NOT NULL CHECK (baseline_margin >= 0),
    margin_gap_vs_baseline bigint NOT NULL,
    breakeven_units        integer CHECK (breakeven_units IS NULL OR breakeven_units >= 0),
    promo_flag             smallint NOT NULL CHECK (promo_flag IN (0, 1)),
    negative_margin_flag   smallint NOT NULL CHECK (negative_margin_flag IN (0, 1)),
    zero_volume_flag       smallint NOT NULL CHECK (zero_volume_flag IN (0, 1)),
    breakeven_met_flag     smallint NOT NULL CHECK (breakeven_met_flag IN (0, 1)),
    margin_erosion_flag    smallint NOT NULL CHECK (margin_erosion_flag IN (0, 1)),
    endcap_flag            smallint NOT NULL CHECK (endcap_flag IN (0, 1)),
    flyer_flag             smallint NOT NULL CHECK (flyer_flag IN (0, 1)),
    posm_flag              smallint NOT NULL CHECK (posm_flag IN (0, 1)),
    CHECK (gross_revenue - discount_value = net_revenue),
    CHECK (net_revenue - cogs = gross_margin),
    CHECK (breakeven_met_flag <= promo_flag),
    CHECK (margin_erosion_flag <= promo_flag),
    CHECK (NOT (negative_margin_flag = 1 AND breakeven_met_flag = 1))
);

WITH baseline AS (
    SELECT ds.sku_code,
           extract(isodow FROM ds.sale_date)::smallint AS iso_weekday,
           round(avg(ds.units)::numeric, 2) AS baseline_units
    FROM daily_sale ds
    WHERE ds.promo_id IS NULL
    GROUP BY ds.sku_code, extract(isodow FROM ds.sale_date)
),
enriched AS (
    SELECT ds.sale_id,
           to_char(ds.sale_date, 'YYYYMMDD')::int AS date_key,
           sk.sku_key,
           coalesce(dp.promo_key, 0) AS promo_key,
           ds.units,
           sk.list_price,
           sk.cost,
           coalesce(dp.discount_rate, 0.00::numeric(4,2)) AS discount_rate,
           round(sk.list_price * (1 - coalesce(dp.discount_rate, 0.00)))::integer AS net_price,
           b.baseline_units,
           round(b.baseline_units * (sk.list_price - sk.cost))::bigint AS baseline_margin,
           (ds.promo_id IS NOT NULL)::int AS promo_flag,
           (EXISTS (SELECT 1 FROM sale_tag st JOIN tag t USING (tag_id)
                    WHERE st.sale_id = ds.sale_id AND t.tag_name = 'Endcap'))::int AS endcap_flag,
           (EXISTS (SELECT 1 FROM sale_tag st JOIN tag t USING (tag_id)
                    WHERE st.sale_id = ds.sale_id AND t.tag_name = 'Flyer'))::int AS flyer_flag,
           (EXISTS (SELECT 1 FROM sale_tag st JOIN tag t USING (tag_id)
                    WHERE st.sale_id = ds.sale_id AND t.tag_name = 'POSM'))::int AS posm_flag
    FROM daily_sale ds
    JOIN dim_sku sk ON sk.sku_code = ds.sku_code
    LEFT JOIN dim_promo dp ON dp.promo_id = ds.promo_id
    JOIN baseline b ON b.sku_code = ds.sku_code AND b.iso_weekday = extract(isodow FROM ds.sale_date)::smallint
)
INSERT INTO fact_daily_sale
SELECT e.sale_id,
       e.date_key,
       e.sku_key,
       e.promo_key,
       e.units,
       e.list_price,
       e.cost,
       e.discount_rate,
       e.net_price,
       e.net_price - e.cost AS unit_margin,
       e.units::bigint * e.list_price AS gross_revenue,
       e.units::bigint * (e.list_price - e.net_price) AS discount_value,
       e.units::bigint * e.net_price AS net_revenue,
       e.units::bigint * e.cost AS cogs,
       e.units::bigint * (e.net_price - e.cost) AS gross_margin,
       e.baseline_units,
       e.baseline_margin,
       (e.units::bigint * (e.net_price - e.cost)) - e.baseline_margin AS margin_gap_vs_baseline,
       CASE
           WHEN e.promo_flag = 1 AND (e.net_price - e.cost) > 0
           THEN ceil(e.baseline_margin::numeric / (e.net_price - e.cost))::integer
           ELSE NULL
       END AS breakeven_units,
       e.promo_flag,
       ((e.net_price - e.cost) < 0)::int AS negative_margin_flag,
       (e.units = 0)::int AS zero_volume_flag,
       CASE
           WHEN e.promo_flag = 1 AND (e.net_price - e.cost) > 0
                AND e.units >= ceil(e.baseline_margin::numeric / (e.net_price - e.cost))
           THEN 1 ELSE 0
       END AS breakeven_met_flag,
       CASE
           WHEN e.promo_flag = 1
                AND (e.units::bigint * (e.net_price - e.cost)) < e.baseline_margin
           THEN 1 ELSE 0
       END AS margin_erosion_flag,
       e.endcap_flag,
       e.flyer_flag,
       e.posm_flag
FROM enriched e;

CREATE INDEX fact_sale_date_idx  ON fact_daily_sale (date_key);
CREATE INDEX fact_sale_sku_idx   ON fact_daily_sale (sku_key);
CREATE INDEX fact_sale_promo_idx ON fact_daily_sale (promo_key);
