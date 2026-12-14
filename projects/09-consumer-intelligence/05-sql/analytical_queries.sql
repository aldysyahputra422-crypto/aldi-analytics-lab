SELECT month_start, product, issue,
       sum(complaints) AS complaints, sum(late) AS late, sum(monetary) AS monetary,
       round(100.0 * sum(timely)/nullif(sum(complaints),0),2) AS timely_pct,
       round(100.0 * sum(complaints)/(SELECT sum(complaints) FROM reporting_mart),2) AS portfolio_share_pct
FROM reporting_mart
GROUP BY GROUPING SETS ((), (month_start), (product), (product,issue), (month_start,product))
ORDER BY month_start NULLS FIRST, product COLLATE "C" NULLS FIRST, issue COLLATE "C" NULLS FIRST;
