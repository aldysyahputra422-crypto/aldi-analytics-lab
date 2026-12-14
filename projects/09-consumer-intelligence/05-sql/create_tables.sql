-- The safe input is one observed product/issue/month, not an individual record.
CREATE TEMP TABLE stage (
    month_start date NOT NULL, product text NOT NULL, issue text NOT NULL,
    complaints int NOT NULL, late int NOT NULL, monetary int NOT NULL,
    PRIMARY KEY (month_start, product, issue)
) ON COMMIT DROP;

CREATE TABLE product (
    product_id smallint PRIMARY KEY,
    product text NOT NULL UNIQUE
);
CREATE TABLE issue (
    issue_id smallint PRIMARY KEY,
    issue text NOT NULL UNIQUE
);
CREATE TABLE complaint_month (
    month_start date NOT NULL,
    product_id smallint NOT NULL REFERENCES product,
    issue_id smallint NOT NULL REFERENCES issue,
    complaints int NOT NULL,
    late int NOT NULL,
    monetary int NOT NULL,
    PRIMARY KEY (month_start, product_id, issue_id)
);
