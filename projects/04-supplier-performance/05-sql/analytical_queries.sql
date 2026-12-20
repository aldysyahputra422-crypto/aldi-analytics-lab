-- name: kpi
WITH elig AS (
    SELECT * FROM reporting_mart WHERE eligible_concentration_flag = 1
),
sup_totals AS (
    SELECT supplier_code, sum(award_value_idr) AS val,
           row_number() OVER (ORDER BY sum(award_value_idr) DESC, supplier_code COLLATE "C") AS rk
    FROM elig GROUP BY supplier_code
),
tot AS (SELECT sum(val) AS total_elig FROM sup_totals)
SELECT (SELECT count(*) FROM reporting_mart) AS total_awards,
       (SELECT count(*) FROM elig) AS eligible_awards,
       round(100.0 * (SELECT count(*) FROM elig) / (SELECT count(*) FROM reporting_mart), 2) AS eligible_coverage_pct,
       (SELECT sum(multi_supplier_flag) FROM reporting_mart) AS multi_supplier_awards,
       (SELECT count(*) FROM reporting_mart WHERE buyer_id IS NULL) AS missing_buyer_awards,
       (SELECT sum(placeholder_pub_date_flag) FROM reporting_mart) AS placeholder_pub_dates,
       round((SELECT sum(award_value_idr) FROM reporting_mart), 2) AS total_value_idr,
       round((SELECT total_elig FROM tot), 2) AS eligible_value_idr,
       (SELECT count(DISTINCT buyer_id) FROM elig) AS buyers,
       (SELECT count(*) FROM supplier) AS canonical_suppliers,
       (SELECT sum(raw_id_count) FROM supplier) AS raw_supplier_ids,
       round(100.0 * (SELECT sum(val) FILTER (WHERE rk <= 5) FROM sup_totals) / (SELECT total_elig FROM tot), 2) AS overall_top5_pct,
       round(100.0 * (SELECT sum(val) FILTER (WHERE rk <= 10) FROM sup_totals) / (SELECT total_elig FROM tot), 2) AS overall_top10_pct,
       round((SELECT sum(power(100.0 * val / total_elig, 2)) FROM sup_totals, tot)::numeric, 1) AS overall_hhi,
       round((SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY award_to_min_ratio) FROM reporting_mart)::numeric, 4) AS median_award_to_min_ratio,
       round((SELECT avg(award_to_min_ratio) FROM reporting_mart)::numeric, 4) AS avg_award_to_min_ratio,
       round((SELECT percentile_cont(0.5) WITHIN GROUP (ORDER BY days_pub_to_award) FROM reporting_mart WHERE days_pub_to_award IS NOT NULL)::numeric, 1) AS median_days_pub_to_award;

-- name: monthly
SELECT month_start,
       count(*) AS awards,
       sum(eligible_concentration_flag) AS eligible_awards,
       round(sum(award_value_idr), 2) AS total_value_idr,
       round(sum(eligible_value_idr), 2) AS eligible_value_idr,
       count(DISTINCT buyer_id) AS buyers,
       count(DISTINCT supplier_code) FILTER (WHERE eligible_concentration_flag = 1) AS suppliers,
       round(percentile_cont(0.5) WITHIN GROUP (ORDER BY award_to_min_ratio)::numeric, 4) AS median_ratio,
       round(avg(days_pub_to_award) FILTER (WHERE days_pub_to_award IS NOT NULL)::numeric, 1) AS avg_days_pub_to_award,
       sum(placeholder_pub_date_flag) AS placeholder_pub_dates
FROM reporting_mart
GROUP BY month_start
ORDER BY month_start;

-- name: category
SELECT category, subcategory,
       count(*) AS awards,
       sum(eligible_concentration_flag) AS eligible_awards,
       round(sum(award_value_idr), 2) AS total_value_idr,
       round(100.0 * sum(award_value_idr) / (SELECT sum(award_value_idr) FROM reporting_mart), 2) AS value_share_pct,
       round(percentile_cont(0.5) WITHIN GROUP (ORDER BY award_value_idr)::numeric, 2) AS median_value_idr,
       round(percentile_cont(0.5) WITHIN GROUP (ORDER BY award_to_min_ratio)::numeric, 4) AS median_ratio,
       sum(placeholder_pub_date_flag) AS placeholder_pub_dates
FROM reporting_mart
GROUP BY GROUPING SETS ((category), (category, subcategory))
ORDER BY category COLLATE "C", subcategory COLLATE "C" NULLS FIRST;

-- name: buyer_type
SELECT buyer_type,
       count(DISTINCT buyer_id) AS buyers,
       count(*) AS awards,
       round(sum(award_value_idr), 2) AS total_value_idr,
       round(100.0 * sum(award_value_idr) / (SELECT sum(award_value_idr) FROM reporting_mart), 2) AS value_share_pct,
       round(percentile_cont(0.5) WITHIN GROUP (ORDER BY award_to_min_ratio)::numeric, 4) AS median_ratio
FROM reporting_mart
GROUP BY buyer_type
ORDER BY total_value_idr DESC;

-- name: buyer_concentration
WITH bs AS (
    SELECT buyer_id, buyer_name, buyer_type, supplier_code,
           count(*) AS sup_awards,
           sum(award_value_idr) AS sup_value_idr,
           max(award_value_idr) AS sup_max_award_idr
    FROM reporting_mart
    WHERE eligible_concentration_flag = 1
    GROUP BY buyer_id, buyer_name, buyer_type, supplier_code
),
ranked AS (
    SELECT *,
           sum(sup_value_idr) OVER (PARTITION BY buyer_id) AS buyer_total_idr,
           sum(sup_awards) OVER (PARTITION BY buyer_id) AS buyer_awards,
           count(*) OVER (PARTITION BY buyer_id) AS buyer_suppliers,
           row_number() OVER (PARTITION BY buyer_id ORDER BY sup_value_idr DESC, supplier_code COLLATE "C") AS rk
    FROM bs
)
SELECT buyer_id, buyer_name, buyer_type,
       max(buyer_awards)::int AS awards,
       max(buyer_suppliers)::int AS suppliers,
       round(max(buyer_total_idr), 2) AS total_value_idr,
       round(sum(sup_value_idr) FILTER (WHERE rk = 1), 2) AS top1_value_idr,
       round(100.0 * sum(sup_value_idr) FILTER (WHERE rk = 1) / max(buyer_total_idr), 2) AS top1_pct,
       round(sum(sup_value_idr) FILTER (WHERE rk <= 5), 2) AS top5_value_idr,
       round(100.0 * sum(sup_value_idr) FILTER (WHERE rk <= 5) / max(buyer_total_idr), 2) AS top5_pct,
       round(sum(power(100.0 * sup_value_idr / buyer_total_idr, 2))::numeric, 1) AS hhi,
       CASE
           WHEN sum(power(100.0 * sup_value_idr / buyer_total_idr, 2)) >= 2500 THEN 'Tinggi (>=2500)'
           WHEN sum(power(100.0 * sup_value_idr / buyer_total_idr, 2)) >= 1500 THEN 'Sedang (1500-2499)'
           ELSE 'Rendah (<1500)'
       END AS hhi_band,
       max(sup_awards) FILTER (WHERE rk = 1) AS top1_awards,
       round(max(sup_max_award_idr) FILTER (WHERE rk = 1), 2) AS top1_max_single_award_idr,
       round(100.0 * max(sup_max_award_idr) FILTER (WHERE rk = 1) / max(buyer_total_idr), 2) AS top1_single_award_pct
FROM ranked
GROUP BY buyer_id, buyer_name, buyer_type
ORDER BY total_value_idr DESC, buyer_id COLLATE "C";

-- name: high_concentration_buyers
WITH bs AS (
    SELECT buyer_id, buyer_name, buyer_type, supplier_code,
           count(*) AS sup_awards,
           sum(award_value_idr) AS sup_value_idr,
           max(award_value_idr) AS sup_max_award_idr
    FROM reporting_mart
    WHERE eligible_concentration_flag = 1
    GROUP BY buyer_id, buyer_name, buyer_type, supplier_code
),
ranked AS (
    SELECT *,
           sum(sup_value_idr) OVER (PARTITION BY buyer_id) AS buyer_total_idr,
           sum(sup_awards) OVER (PARTITION BY buyer_id) AS buyer_awards,
           count(*) OVER (PARTITION BY buyer_id) AS buyer_suppliers,
           row_number() OVER (PARTITION BY buyer_id ORDER BY sup_value_idr DESC, supplier_code COLLATE "C") AS rk
    FROM bs
),
agg AS (
    SELECT buyer_id, buyer_name, buyer_type,
           max(buyer_awards)::int AS awards,
           max(buyer_suppliers)::int AS suppliers,
           round(max(buyer_total_idr), 2) AS total_value_idr,
           round(100.0 * sum(sup_value_idr) FILTER (WHERE rk = 1) / max(buyer_total_idr), 2) AS top1_pct,
           round(100.0 * sum(sup_value_idr) FILTER (WHERE rk <= 5) / max(buyer_total_idr), 2) AS top5_pct,
           round(sum(power(100.0 * sup_value_idr / buyer_total_idr, 2))::numeric, 1) AS hhi,
           max(sup_awards) FILTER (WHERE rk = 1) AS top1_awards,
           round(100.0 * max(sup_max_award_idr) FILTER (WHERE rk = 1) / max(buyer_total_idr), 2) AS top1_single_award_pct
    FROM ranked
    GROUP BY buyer_id, buyer_name, buyer_type
)
SELECT * FROM agg
WHERE awards >= 20 AND total_value_idr >= 100000000000
ORDER BY hhi DESC, total_value_idr DESC;

-- name: sensitivity_ex_max_award
-- Compare concentration with and without each buyer's single largest award for key buyers.
WITH key_buyers AS (
    SELECT unnest(ARRAY['D181','D398','D25','L25','D498','D212','K32','K23','K18','L47']) AS buyer_id
),
base AS (
    SELECT m.buyer_id, m.buyer_name, m.ocid, m.supplier_code, m.award_value_idr,
           row_number() OVER (PARTITION BY m.buyer_id ORDER BY m.award_value_idr DESC, m.ocid COLLATE "C") AS award_rk
    FROM reporting_mart m
    JOIN key_buyers kb USING (buyer_id)
    WHERE m.eligible_concentration_flag = 1
),
full_sup AS (
    SELECT buyer_id, buyer_name, supplier_code, sum(award_value_idr) AS val,
           sum(sum(award_value_idr)) OVER (PARTITION BY buyer_id) AS tot,
           row_number() OVER (PARTITION BY buyer_id ORDER BY sum(award_value_idr) DESC, supplier_code COLLATE "C") AS rk
    FROM base GROUP BY buyer_id, buyer_name, supplier_code
),
ex_sup AS (
    SELECT buyer_id, supplier_code, sum(award_value_idr) AS val,
           sum(sum(award_value_idr)) OVER (PARTITION BY buyer_id) AS tot,
           row_number() OVER (PARTITION BY buyer_id ORDER BY sum(award_value_idr) DESC, supplier_code COLLATE "C") AS rk
    FROM base WHERE award_rk > 1 GROUP BY buyer_id, supplier_code
),
f_agg AS (
    SELECT buyer_id, buyer_name,
           round(max(tot), 2) AS total_value_idr,
           round(100.0 * sum(val) FILTER (WHERE rk = 1) / max(tot), 2) AS top1_pct,
           round(100.0 * sum(val) FILTER (WHERE rk <= 5) / max(tot), 2) AS top5_pct,
           round(sum(power(100.0 * val / tot, 2))::numeric, 1) AS hhi
    FROM full_sup GROUP BY buyer_id, buyer_name
),
e_agg AS (
    SELECT buyer_id,
           round(max(tot), 2) AS ex_total_value_idr,
           round(100.0 * sum(val) FILTER (WHERE rk = 1) / max(tot), 2) AS ex_top1_pct,
           round(100.0 * sum(val) FILTER (WHERE rk <= 5) / max(tot), 2) AS ex_top5_pct,
           round(sum(power(100.0 * val / tot, 2))::numeric, 1) AS ex_hhi
    FROM ex_sup GROUP BY buyer_id
)
SELECT f.buyer_id, f.buyer_name, f.total_value_idr, f.top1_pct, f.top5_pct, f.hhi,
       e.ex_total_value_idr, e.ex_top1_pct, e.ex_top5_pct, e.ex_hhi,
       round((f.hhi - e.ex_hhi)::numeric, 1) AS hhi_drop_ex_max_award
FROM f_agg f JOIN e_agg e USING (buyer_id)
ORDER BY f.hhi DESC;

-- name: hhi_band_summary
WITH bs AS (
    SELECT buyer_id, supplier_code, count(*) AS a, sum(award_value_idr) AS v
    FROM reporting_mart WHERE eligible_concentration_flag = 1
    GROUP BY buyer_id, supplier_code
),
buyer_hhi AS (
    SELECT buyer_id, sum(a)::int AS awards, sum(v) AS total_value_idr,
           sum(power(100.0 * v / buyer_tot, 2)) AS hhi
    FROM (
        SELECT buyer_id, a, v, sum(v) OVER (PARTITION BY buyer_id) AS buyer_tot FROM bs
    ) y
    GROUP BY buyer_id
)
SELECT band,
       count(*) AS all_buyers,
       round(sum(total_value_idr), 2) AS all_buyers_value_idr,
       count(*) FILTER (WHERE awards >= 20) AS buyers_20plus_awards,
       round(coalesce(sum(total_value_idr) FILTER (WHERE awards >= 20), 0), 2) AS buyers_20plus_value_idr,
       count(*) FILTER (WHERE awards >= 20 AND total_value_idr >= 100000000000) AS buyers_20plus_100b_plus
FROM (
    SELECT *, CASE WHEN hhi >= 2500 THEN 'Tinggi (>=2500)'
                   WHEN hhi >= 1500 THEN 'Sedang (1500-2499)'
                   ELSE 'Rendah (<1500)' END AS band
    FROM buyer_hhi
) z
GROUP BY band
ORDER BY CASE band WHEN 'Tinggi (>=2500)' THEN 1 WHEN 'Sedang (1500-2499)' THEN 2 ELSE 3 END;

-- name: volume_vs_concentration
WITH bs AS (
    SELECT buyer_id, supplier_code, count(*) AS a, sum(award_value_idr) AS v
    FROM reporting_mart WHERE eligible_concentration_flag = 1
    GROUP BY buyer_id, supplier_code
),
bh AS (
    SELECT buyer_id, sum(a)::int AS awards, sum(v) AS total_value_idr,
           sum(power(100.0 * v / buyer_tot, 2)) AS hhi
    FROM (SELECT buyer_id, a, v, sum(v) OVER (PARTITION BY buyer_id) AS buyer_tot FROM bs) x
    GROUP BY buyer_id
),
rk AS (
    SELECT *, row_number() OVER (ORDER BY total_value_idr DESC, buyer_id COLLATE "C") AS val_rk
    FROM bh
)
SELECT count(*) FILTER (WHERE val_rk <= 10) AS top10_buyers,
       round(100.0 * sum(total_value_idr) FILTER (WHERE val_rk <= 10) / sum(total_value_idr), 2) AS top10_value_share_pct,
       round(100.0 * sum(awards) FILTER (WHERE val_rk <= 10) / sum(awards), 2) AS top10_award_share_pct,
       count(*) FILTER (WHERE awards >= 20) AS buyers_20plus,
       round(corr(awards, hhi) FILTER (WHERE awards >= 20)::numeric, 3) AS corr_awards_hhi_20plus,
       round(corr(total_value_idr::double precision, hhi) FILTER (WHERE awards >= 20)::numeric, 3) AS corr_value_hhi_20plus
FROM rk;

-- name: looker_scenarios
-- Exact reconciliation values for Looker Studio default view and 2 filter scenarios.
SELECT 'Default: Semua 2023' AS scenario,
       count(*) AS awards,
       sum(eligible_concentration_flag) AS eligible_awards,
       round(sum(eligible_value_idr), 2) AS eligible_value_idr,
       count(DISTINCT buyer_id) FILTER (WHERE eligible_concentration_flag = 1) AS buyers,
       count(DISTINCT supplier_code) FILTER (WHERE eligible_concentration_flag = 1) AS suppliers,
       round(100.0 * sum(CASE WHEN in_buyer_top5_flag = 1 THEN eligible_value_idr ELSE 0 END) / nullif(sum(eligible_value_idr), 0), 2) AS weighted_buyer_top5_pct,
       round(avg(award_to_min_ratio)::numeric, 4) AS avg_ratio
FROM reporting_mart
UNION ALL
SELECT 'Filter 1: Kategori = Barang (Goods)',
       count(*), sum(eligible_concentration_flag), round(sum(eligible_value_idr), 2),
       count(DISTINCT buyer_id) FILTER (WHERE eligible_concentration_flag = 1),
       count(DISTINCT supplier_code) FILTER (WHERE eligible_concentration_flag = 1),
       round(100.0 * sum(CASE WHEN in_buyer_top5_flag = 1 THEN eligible_value_idr ELSE 0 END) / nullif(sum(eligible_value_idr), 0), 2),
       round(avg(award_to_min_ratio)::numeric, 4)
FROM reporting_mart WHERE category = 'Barang'
UNION ALL
SELECT 'Filter 2: Tipe = Kementerian & Q4 (Okt-Des 2023)',
       count(*), sum(eligible_concentration_flag), round(sum(eligible_value_idr), 2),
       count(DISTINCT buyer_id) FILTER (WHERE eligible_concentration_flag = 1),
       count(DISTINCT supplier_code) FILTER (WHERE eligible_concentration_flag = 1),
       round(100.0 * sum(CASE WHEN in_buyer_top5_flag = 1 THEN eligible_value_idr ELSE 0 END) / nullif(sum(eligible_value_idr), 0), 2),
       round(avg(award_to_min_ratio)::numeric, 4)
FROM reporting_mart WHERE buyer_type = 'Kementerian' AND quarter_label = 'Q4';
