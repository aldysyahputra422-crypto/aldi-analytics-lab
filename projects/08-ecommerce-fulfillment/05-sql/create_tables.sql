-- Staging table (one row per 2017 order from orders_clean.csv) and IBGE state reference.
CREATE TABLE stage (
    order_id                char(32) NOT NULL,
    customer_id             char(32) NOT NULL,
    customer_unique_id      char(32) NOT NULL,
    order_status            text NOT NULL,
    purchase_date           date NOT NULL,
    approved_date           date,
    carrier_date            date,
    delivered_date          date,
    estimated_date          date NOT NULL,
    customer_state          char(2) NOT NULL,
    carrier_after_delivered boolean NOT NULL,
    approved_after_carrier  boolean NOT NULL
);

CREATE TABLE state_reference (
    state_code  char(2) PRIMARY KEY,
    state_name  text NOT NULL,
    ibge_region text NOT NULL
);

-- 3NF entity tables: brazil_state, order_status, customer_account, customer, orders.
CREATE TABLE brazil_state (
    state_code  char(2) PRIMARY KEY,
    state_name  text NOT NULL,
    ibge_region text NOT NULL
);

CREATE TABLE order_status (
    status_id    smallint PRIMARY KEY,
    status_code  text NOT NULL UNIQUE,
    status_group text NOT NULL,
    is_delivered boolean NOT NULL,
    is_canceled  boolean NOT NULL
);

CREATE TABLE customer_account (
    account_id         integer PRIMARY KEY,
    customer_unique_id char(32) NOT NULL UNIQUE
);

CREATE TABLE customer (
    customer_id char(32) PRIMARY KEY,
    account_id  integer NOT NULL,
    state_code  char(2) NOT NULL
);

CREATE TABLE orders (
    order_id                char(32) PRIMARY KEY,
    customer_id             char(32) NOT NULL UNIQUE,
    status_id               smallint NOT NULL,
    purchase_date           date NOT NULL,
    approved_date           date,
    carrier_date            date,
    delivered_date          date,
    estimated_date          date NOT NULL,
    carrier_after_delivered boolean NOT NULL,
    approved_after_carrier  boolean NOT NULL
);
