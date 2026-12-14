-- Run in a dedicated local database, in one transaction.
DROP SCHEMA IF EXISTS p01 CASCADE;
CREATE SCHEMA p01;
SET LOCAL search_path = p01, pg_catalog;
