-- One row per award, denormalized from the star for Google Sheets (02_CLEAN_DATA) and Looker Studio.
CREATE VIEW reporting_mart AS
WITH buyer_sup_rank AS (
    SELECT buyer_key, supplier_key,
           row_number() OVER (PARTITION BY buyer_key ORDER BY sum(award_value_idr) DESC, supplier_key) AS sup_rk
    FROM fact_award
    WHERE eligible_concentration_flag = 1
    GROUP BY buyer_key, supplier_key
)
SELECT f.ocid,
       f.award_id,
       d.full_date AS award_date,
       d.month_start,
       'Q' || d.quarter AS quarter_label,
       b.buyer_id,
       b.buyer_name,
       b.buyer_type_name AS buyer_type,
       pe.procuring_entity_name,
       c.category_label AS category,
       c.subcategory_label AS subcategory,
       s.supplier_code,
       f.award_value_idr,
       f.tender_min_value_idr,
       f.award_to_min_ratio,
       f.supplier_count,
       f.eligible_concentration_flag,
       f.multi_supplier_flag,
       f.placeholder_pub_date_flag,
       f.days_pub_to_award,
       CASE WHEN f.eligible_concentration_flag = 1 THEN f.award_value_idr ELSE 0 END AS eligible_value_idr,
       CASE WHEN f.eligible_concentration_flag = 1 AND r.sup_rk <= 5 THEN 1 ELSE 0 END AS in_buyer_top5_flag,
       CASE WHEN f.eligible_concentration_flag = 1 AND r.sup_rk = 1 THEN 1 ELSE 0 END AS in_buyer_top1_flag
FROM fact_award f
JOIN dim_date d USING (date_key)
JOIN dim_buyer b USING (buyer_key)
JOIN dim_procuring_entity pe USING (procuring_entity_key)
JOIN dim_category c USING (category_key)
JOIN dim_supplier s USING (supplier_key)
LEFT JOIN buyer_sup_rank r ON r.buyer_key = f.buyer_key AND r.supplier_key = f.supplier_key;
