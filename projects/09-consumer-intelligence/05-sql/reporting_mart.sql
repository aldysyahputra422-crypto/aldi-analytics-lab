-- One row per complaint, denormalized from the star for Google Sheets and Looker Studio.
CREATE VIEW reporting_mart AS
SELECT f.complaint_id, d.full_date AS date_received, d.month_start,
       p.product_name AS product, p.sub_product_name AS sub_product,
       i.issue_name AS issue, i.sub_issue_name AS sub_issue,
       co.company_name AS company, g.state_code AS state, g.state_name, g.census_region,
       ch.channel_name AS submitted_via, r.response_name AS company_response,
       CASE f.late_flag WHEN 1 THEN 'No' ELSE 'Yes' END AS timely_response,
       f.late_flag, f.monetary_relief_flag, f.any_relief_flag,
       f.older_american_flag, f.servicemember_flag, f.days_to_company
FROM fact_complaint f
JOIN dim_date d USING (date_key) JOIN dim_product p USING (product_key)
JOIN dim_issue i USING (issue_key) JOIN dim_company co USING (company_key)
JOIN dim_geography g USING (geography_key) JOIN dim_channel ch USING (channel_key)
JOIN dim_response r USING (response_key);
