ALTER TABLE complaint_month
    ADD CHECK (month_start BETWEEN DATE '2024-01-01' AND DATE '2024-12-01'
               AND extract(day FROM month_start) = 1),
    ADD CHECK (complaints > 0),
    ADD CHECK (late BETWEEN 0 AND complaints),
    ADD CHECK (monetary BETWEEN 0 AND complaints);
ALTER TABLE product ADD CHECK (length(trim(product)) > 0);
ALTER TABLE issue ADD CHECK (length(trim(issue)) > 0);
