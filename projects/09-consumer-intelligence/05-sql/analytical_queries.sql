-- name: kpi
SELECT count(*) AS complaints, sum(1 - late_flag) AS timely, sum(late_flag) AS late,
       round(100.0 * sum(1 - late_flag) / count(*), 2) AS timely_pct,
       round(100.0 * sum(late_flag) / count(*), 2) AS late_pct,
       sum(monetary_relief_flag) AS monetary_relief,
       round(100.0 * sum(monetary_relief_flag) / count(*), 2) AS monetary_relief_pct,
       count(DISTINCT company) AS companies, count(DISTINCT state) AS states
FROM reporting_mart;

-- name: monthly
SELECT month_start, count(*) AS complaints, sum(late_flag) AS late,
       round(100.0 * sum(late_flag) / count(*), 2) AS late_pct,
       sum(monetary_relief_flag) AS monetary_relief
FROM reporting_mart GROUP BY 1 ORDER BY 1;

-- name: product
SELECT product, sub_product, count(*) AS complaints, sum(late_flag) AS late,
       round(100.0 * sum(late_flag) / count(*), 2) AS late_pct,
       sum(monetary_relief_flag) AS monetary_relief,
       round(100.0 * sum(monetary_relief_flag) / count(*), 2) AS monetary_relief_pct
FROM reporting_mart GROUP BY GROUPING SETS ((product), (product, sub_product))
ORDER BY product COLLATE "C", sub_product COLLATE "C" NULLS FIRST;

-- name: issue_pareto
SELECT issue, complaints, late, late_pct, monetary_relief_pct,
       round(100.0 * sum(complaints) OVER (ORDER BY complaints DESC, issue COLLATE "C")
             / sum(complaints) OVER (), 2) AS cumulative_pct
FROM (SELECT issue, count(*) AS complaints, sum(late_flag) AS late,
             round(100.0 * sum(late_flag) / count(*), 2) AS late_pct,
             round(100.0 * sum(monetary_relief_flag) / count(*), 2) AS monetary_relief_pct
      FROM reporting_mart GROUP BY issue) s
ORDER BY complaints DESC, issue COLLATE "C";

-- name: company
-- Rates are shown only beside the complaint count; small companies are not ranked by rate.
SELECT company, count(*) AS complaints, sum(late_flag) AS late,
       round(100.0 * sum(late_flag) / count(*), 2) AS late_pct,
       sum(monetary_relief_flag) AS monetary_relief,
       round(100.0 * sum(monetary_relief_flag) / count(*), 2) AS monetary_relief_pct,
       round(100.0 * count(*) / sum(count(*)) OVER (), 2) AS share_pct
FROM reporting_mart GROUP BY company ORDER BY complaints DESC, company COLLATE "C";

-- name: company_concentration
SELECT count(*) FILTER (WHERE rk <= 10) AS top10_companies,
       round(100.0 * sum(complaints) FILTER (WHERE rk <= 10) / sum(complaints), 2) AS top10_complaint_share_pct,
       round(100.0 * sum(late) FILTER (WHERE rk <= 10) / sum(late), 2) AS top10_late_share_pct,
       round(corr(complaints, late_pct) FILTER (WHERE complaints >= 100)::numeric, 3) AS corr_volume_late_rate_100plus,
       count(*) FILTER (WHERE complaints >= 100) AS companies_100plus
FROM (SELECT company, count(*) AS complaints, sum(late_flag) AS late,
             100.0 * sum(late_flag) / count(*) AS late_pct,
             row_number() OVER (ORDER BY count(*) DESC, company COLLATE "C") AS rk
      FROM reporting_mart GROUP BY company) s;

-- name: product_issue
SELECT product, issue, count(*) AS complaints, sum(late_flag) AS late,
       round(100.0 * sum(late_flag) / count(*), 2) AS late_pct
FROM reporting_mart GROUP BY product, issue ORDER BY late DESC, complaints DESC;

-- name: region
SELECT census_region, count(*) AS complaints, sum(late_flag) AS late,
       round(100.0 * sum(late_flag) / count(*), 2) AS late_pct,
       round(100.0 * sum(monetary_relief_flag) / count(*), 2) AS monetary_relief_pct
FROM reporting_mart GROUP BY 1 ORDER BY complaints DESC;

-- name: channel_response
SELECT submitted_via, company_response, count(*) AS complaints, sum(late_flag) AS late
FROM reporting_mart GROUP BY GROUPING SETS ((submitted_via), (company_response))
ORDER BY submitted_via NULLS LAST, company_response;

-- name: quarter_product
SELECT product, extract(quarter FROM month_start)::int AS quarter, count(*) AS complaints,
       sum(late_flag) AS late, round(100.0 * sum(late_flag) / count(*), 2) AS late_pct
FROM reporting_mart GROUP BY 1, 2 ORDER BY 1, 2;

-- name: company_month_alerts
-- Backtest of the proposed alert: late rate above 20% on at least 30 complaints in one company-month.
-- Complaints are grouped by the month their timeliness becomes known (sent to company + 15 days),
-- so an alert never uses a status that was not yet observable in that month.
SELECT company, date_trunc('month', date_received + days_to_company + 15)::date AS status_known_month,
       count(*) AS complaints, sum(late_flag) AS late,
       round(100.0 * sum(late_flag) / count(*), 2) AS late_pct
FROM reporting_mart GROUP BY 1, 2
HAVING count(*) >= 30 AND sum(late_flag) > 0.2 * count(*)
ORDER BY company COLLATE "C", status_known_month;

-- name: incomm_monthly
SELECT month_start, count(*) AS complaints, sum(late_flag) AS late,
       round(100.0 * sum(late_flag) / count(*), 2) AS late_pct,
       sum(monetary_relief_flag) AS monetary_relief
FROM reporting_mart WHERE company = 'Incomm Holdings Inc.' GROUP BY 1 ORDER BY 1;

-- name: excluding_incomm
-- Sensitivity check: the same slices with and without Incomm Holdings Inc.
WITH m AS (
    SELECT *, company = 'Incomm Holdings Inc.' AS incomm,
           'Q' || extract(quarter FROM month_start)::int AS quarter
    FROM reporting_mart),
d AS (
    SELECT 'product' AS dimension, product AS value, m.* FROM m
    UNION ALL SELECT 'prepaid_quarter', quarter, m.* FROM m WHERE product = 'Prepaid card'
    UNION ALL SELECT 'prepaid_sub_product', sub_product, m.* FROM m WHERE product = 'Prepaid card'
    UNION ALL SELECT 'issue', issue, m.* FROM m)
SELECT dimension, value, count(*) AS complaints, sum(late_flag) AS late,
       round(100.0 * sum(late_flag) / count(*), 2) AS late_pct,
       round(100.0 * sum(monetary_relief_flag) / count(*), 2) AS monetary_relief_pct,
       count(*) FILTER (WHERE NOT incomm) AS ex_complaints,
       sum(late_flag) FILTER (WHERE NOT incomm) AS ex_late,
       round(100.0 * sum(late_flag) FILTER (WHERE NOT incomm)
             / nullif(count(*) FILTER (WHERE NOT incomm), 0), 2) AS ex_late_pct,
       round(100.0 * sum(monetary_relief_flag) FILTER (WHERE NOT incomm)
             / nullif(count(*) FILTER (WHERE NOT incomm), 0), 2) AS ex_monetary_relief_pct
FROM d GROUP BY dimension, value ORDER BY dimension, complaints DESC, value COLLATE "C";
