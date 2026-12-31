-- A small order system that loads orders from CSV files.
CREATE TABLE customers (
    id    INTEGER PRIMARY KEY,
    name  TEXT NOT NULL
);

CREATE TABLE imports (
    id           INTEGER PRIMARY KEY,
    file_name    TEXT NOT NULL,
    started_utc  TEXT NOT NULL,
    status       TEXT NOT NULL
);

-- Every line that arrived in a file, before it is loaded.
CREATE TABLE import_lines (
    import_id     INTEGER NOT NULL REFERENCES imports (id),
    line_no       INTEGER NOT NULL,
    order_ref     TEXT NOT NULL,
    amount_cents  INTEGER NOT NULL,
    PRIMARY KEY (import_id, line_no)
);

-- customer_id has no foreign key and order_ref is not unique.
-- Both gaps are on purpose: they are what makes these faults possible.
CREATE TABLE orders (
    id            INTEGER PRIMARY KEY,
    import_id     INTEGER NOT NULL REFERENCES imports (id),
    order_ref     TEXT NOT NULL,
    customer_id   INTEGER NOT NULL,
    amount_cents  INTEGER NOT NULL,
    status        TEXT NOT NULL,
    ordered_utc   TEXT NOT NULL
);
