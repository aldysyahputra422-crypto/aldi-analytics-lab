-- Run in a dedicated local database, in one transaction.
DROP SCHEMA IF EXISTS p10 CASCADE;
CREATE SCHEMA p10;
SET LOCAL search_path = p10, pg_catalog;
