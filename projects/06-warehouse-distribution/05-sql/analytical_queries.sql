-- name: kpi
SELECT count(*) AS total_units,
       sum(first_wave_flag) AS total_waves,
       sum(first_wave_loc_flag) AS wave_location_pairs,
       round(count(*)::numeric / sum(first_wave_loc_flag), 2) AS intensity,
       round(sum(first_wave_loc_flag)::numeric / sum(first_wave_flag), 2) AS avg_locs_per_wave,
       sum(high_loc_wave_first_flag) AS high_loc_waves,
       round(100.0 * sum(high_loc_wave_first_flag) / sum(first_wave_flag), 2) AS high_loc_wave_pct,
       sum(unmatched_loc_flag) AS unmatched_units,
       round(100.0 * sum(unmatched_loc_flag) / count(*), 2) AS unmatched_unit_pct,
       count(DISTINCT operator_name) AS operators,
       count(DISTINCT reference) AS products,
       count(DISTINCT location_code) AS locations
FROM reporting_mart;

-- name: monthly
SELECT month_start,
       sum(first_wave_flag) AS waves,
       sum(quantity_to_pick) AS units,
       sum(first_wave_loc_flag) AS wave_location_pairs,
       round(sum(first_wave_loc_flag)::numeric / sum(first_wave_flag), 2) AS avg_locs_per_wave,
       round(sum(quantity_to_pick)::numeric / sum(first_wave_loc_flag), 2) AS intensity,
       sum(high_loc_wave_first_flag) AS high_loc_waves,
       round(100.0 * sum(high_loc_wave_first_flag) / sum(first_wave_flag), 2) AS high_loc_wave_pct,
       sum(unmatched_loc_flag) AS unmatched_units,
       round(100.0 * sum(unmatched_loc_flag) / sum(quantity_to_pick), 2) AS unmatched_unit_pct
FROM reporting_mart
GROUP BY month_start
ORDER BY month_start;

-- name: weekly
SELECT week_start,
       sum(first_wave_flag) AS waves,
       sum(quantity_to_pick) AS units,
       sum(first_wave_loc_flag) AS wave_location_pairs,
       round(sum(first_wave_loc_flag)::numeric / sum(first_wave_flag), 2) AS avg_locs_per_wave,
       round(sum(quantity_to_pick)::numeric / sum(first_wave_loc_flag), 2) AS intensity,
       sum(high_loc_wave_first_flag) AS high_loc_waves,
       round(100.0 * sum(high_loc_wave_first_flag) / sum(first_wave_flag), 2) AS high_loc_wave_pct,
       sum(unmatched_loc_flag) AS unmatched_units
FROM reporting_mart
GROUP BY week_start
ORDER BY week_start;

-- name: location_band
SELECT w.location_band,
       count(*) AS waves,
       round(100.0 * count(*) / sum(count(*)) OVER (), 2) AS wave_share_pct,
       sum(w.picked_units) AS units,
       round(100.0 * sum(w.picked_units) / sum(sum(w.picked_units)) OVER (), 2) AS unit_share_pct,
       sum(w.unique_locations) AS wave_location_pairs,
       round(100.0 * sum(w.unique_locations) / sum(sum(w.unique_locations)) OVER (), 2) AS pair_share_pct,
       round(sum(w.picked_units)::numeric / sum(w.unique_locations), 2) AS intensity,
       round(avg(w.unique_aisles), 2) AS avg_aisles,
       round(avg(w.order_count), 2) AS avg_orders
FROM dim_wave w
GROUP BY w.location_band
ORDER BY CASE w.location_band
    WHEN '1 lokasi' THEN 1 WHEN '2-5 lokasi' THEN 2 WHEN '6-10 lokasi' THEN 3
    WHEN '11-17 lokasi' THEN 4 WHEN '18-19 lokasi' THEN 5 ELSE 6 END;

-- name: operator
SELECT operator_name,
       count(DISTINCT wave_number) AS waves,
       sum(quantity_to_pick) AS units,
       count(DISTINCT wave_location_key) AS wave_location_pairs,
       round(count(DISTINCT wave_location_key)::numeric / count(DISTINCT wave_number), 2) AS avg_locs_per_wave,
       round(sum(quantity_to_pick)::numeric / count(DISTINCT wave_location_key), 2) AS intensity,
       count(DISTINCT CASE WHEN location_band IN ('18-19 lokasi', '>=20 lokasi') THEN wave_number END) AS high_loc_waves,
       round(100.0 * count(DISTINCT CASE WHEN location_band IN ('18-19 lokasi', '>=20 lokasi') THEN wave_number END)
             / count(DISTINCT wave_number), 2) AS high_loc_wave_pct,
       sum(unmatched_loc_flag) AS unmatched_units
FROM reporting_mart
GROUP BY operator_name
ORDER BY waves DESC, operator_name;

-- name: abc_class
SELECT abc_code,
       sum(quantity_to_pick) AS units,
       round(100.0 * sum(quantity_to_pick) / sum(sum(quantity_to_pick)) OVER (), 2) AS unit_share_pct,
       count(DISTINCT reference) AS products,
       count(DISTINCT location_code) AS unique_locations,
       count(DISTINCT wave_location_key) AS wave_location_pairs,
       round(sum(quantity_to_pick)::numeric / count(DISTINCT wave_location_key), 2) AS intensity,
       sum(unmatched_loc_flag) AS unmatched_units,
       round(100.0 * sum(unmatched_loc_flag) / sum(quantity_to_pick), 2) AS unmatched_unit_pct
FROM reporting_mart
GROUP BY abc_code
ORDER BY abc_code;

-- name: aisle
SELECT aisle_code,
       min(location_mapped) AS location_mapped,
       sum(quantity_to_pick) AS units,
       round(100.0 * sum(quantity_to_pick) / sum(sum(quantity_to_pick)) OVER (), 2) AS unit_share_pct,
       count(DISTINCT location_code) AS unique_locations,
       count(DISTINCT wave_location_key) AS wave_location_pairs,
       round(sum(quantity_to_pick)::numeric / count(DISTINCT wave_location_key), 2) AS intensity,
       sum(unmatched_loc_flag) AS unmatched_units
FROM reporting_mart
GROUP BY aisle_code
ORDER BY units DESC, aisle_code;

-- name: unmatched_locations
SELECT location_code,
       aisle_code,
       sum(quantity_to_pick) AS units,
       round(100.0 * sum(quantity_to_pick) / sum(sum(quantity_to_pick)) OVER (), 2) AS unmatched_share_pct,
       count(DISTINCT wave_number) AS waves,
       count(DISTINCT reference) AS products
FROM reporting_mart
WHERE unmatched_loc_flag = 1
GROUP BY location_code, aisle_code
ORDER BY units DESC, location_code;

-- name: wave_exceptions
SELECT w.wave_number,
       w.wave_date,
       (SELECT string_agg(o.operator_name, ', ' ORDER BY o.operator_name)
          FROM wave_operator wo JOIN operator o USING (operator_id)
         WHERE wo.wave_number = w.wave_number) AS operators,
       w.picked_units,
       w.unique_locations,
       w.unique_aisles,
       round(w.picked_units::numeric / w.unique_locations, 2) AS intensity,
       w.order_count,
       w.ordered_units,
       (SELECT sum(unmatched_loc_flag) FROM fact_pick fp WHERE fp.wave_key = w.wave_key) AS unmatched_units
FROM dim_wave w
ORDER BY w.unique_locations DESC, w.unique_aisles DESC, w.picked_units DESC, w.wave_number
LIMIT 25;

-- name: wave_order_reconciliation
SELECT CASE
           WHEN picked_units = ordered_units THEN 'Exact match (picked = ordered)'
           WHEN picked_units < ordered_units THEN 'Picked < ordered'
           ELSE 'Picked > ordered'
       END AS match_status,
       count(*) AS waves,
       round(100.0 * count(*) / sum(count(*)) OVER (), 2) AS wave_share_pct,
       sum(picked_units) AS picked_units,
       sum(ordered_units) AS ordered_units,
       sum(picked_units - ordered_units) AS net_unit_diff
FROM dim_wave
GROUP BY 1
ORDER BY waves DESC;

-- name: looker_scenarios
SELECT 'Default (Sep-Okt 2023)' AS scenario,
       sum(quantity_to_pick) AS total_units,
       count(DISTINCT wave_number) AS total_waves,
       count(DISTINCT wave_location_key) AS wave_location_pairs,
       round(sum(quantity_to_pick)::numeric / count(DISTINCT wave_location_key), 2) AS intensity,
       round(count(DISTINCT wave_location_key)::numeric / count(DISTINCT wave_number), 2) AS avg_locs_per_wave,
       count(DISTINCT CASE WHEN location_band IN ('18-19 lokasi', '>=20 lokasi') THEN wave_number END) AS high_loc_waves,
       sum(unmatched_loc_flag) AS unmatched_units
FROM reporting_mart
UNION ALL
SELECT 'Filter 1: Oktober 2023 (2023-10-01 s.d. 2023-10-19)',
       sum(quantity_to_pick),
       count(DISTINCT wave_number),
       count(DISTINCT wave_location_key),
       round(sum(quantity_to_pick)::numeric / count(DISTINCT wave_location_key), 2),
       round(count(DISTINCT wave_location_key)::numeric / count(DISTINCT wave_number), 2),
       count(DISTINCT CASE WHEN location_band IN ('18-19 lokasi', '>=20 lokasi') THEN wave_number END),
       sum(unmatched_loc_flag)
FROM reporting_mart
WHERE month_start = DATE '2023-10-01'
UNION ALL
SELECT 'Filter 2: Operator_5',
       sum(quantity_to_pick),
       count(DISTINCT wave_number),
       count(DISTINCT wave_location_key),
       round(sum(quantity_to_pick)::numeric / count(DISTINCT wave_location_key), 2),
       round(count(DISTINCT wave_location_key)::numeric / count(DISTINCT wave_number), 2),
       count(DISTINCT CASE WHEN location_band IN ('18-19 lokasi', '>=20 lokasi') THEN wave_number END),
       sum(unmatched_loc_flag)
FROM reporting_mart
WHERE operator_name = 'Operator_5';
