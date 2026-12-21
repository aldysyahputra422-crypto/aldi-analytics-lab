SET search_path TO p11;

-- Staging: one row per sub-batch of Lampiran 1 after 1NF (date filled, numbers atomic, total row removed).
CREATE TABLE stage (
    source_row     int PRIMARY KEY,
    recheck_date   date NOT NULL,
    day_name       text NOT NULL,
    surface        text NOT NULL,
    ok_qty         int NOT NULL,
    ng_qty         int NOT NULL,
    oleng_04_qty   int NOT NULL,
    oleng_05_qty   int NOT NULL
);

CREATE TABLE stage_event (
    event_id    text PRIMARY KEY,
    event_date  date,
    actor       text NOT NULL,
    event       text NOT NULL,
    channel     text NOT NULL,
    bpm_step    int,
    source      text NOT NULL
);

-- 3NF
CREATE TABLE supplier (supplier_id smallint PRIMARY KEY, supplier_name text NOT NULL UNIQUE);
CREATE TABLE part (part_id smallint PRIMARY KEY, part_name text NOT NULL UNIQUE,
                   supplier_id smallint NOT NULL REFERENCES supplier);
CREATE TABLE lot (lot_no text PRIMARY KEY, part_id smallint NOT NULL REFERENCES part,
                  arrival_date date NOT NULL, incoming_result text NOT NULL);
CREATE TABLE surface_condition (surface_id smallint PRIMARY KEY, surface_label text NOT NULL UNIQUE);
CREATE TABLE recheck_day (recheck_date date PRIMARY KEY, day_name text NOT NULL);
CREATE TABLE recheck_batch (
    source_row    int PRIMARY KEY,
    part_id       smallint NOT NULL REFERENCES part,
    recheck_date  date NOT NULL REFERENCES recheck_day,
    surface_id    smallint NOT NULL REFERENCES surface_condition,
    ok_qty        int NOT NULL,
    ng_qty        int NOT NULL,
    oleng_04_qty  int NOT NULL,
    oleng_05_qty  int NOT NULL
);
CREATE TABLE bpm_step (step_no smallint PRIMARY KEY, pic text NOT NULL, step text NOT NULL, sla_days smallint);
CREATE TABLE case_event (
    event_id    text PRIMARY KEY,
    event_date  date,
    actor       text NOT NULL,
    event       text NOT NULL,
    channel     text NOT NULL,
    written     boolean NOT NULL,
    step_no     smallint REFERENCES bpm_step,
    source      text NOT NULL
);
