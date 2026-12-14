-- The normalized dimensions already form a star. No redundant copies.
CREATE VIEW reporting_mart AS
SELECT month_start, product, issue, complaints, late, monetary,
       complaints - late AS timely
FROM complaint_month JOIN product USING (product_id) JOIN issue USING (issue_id);
