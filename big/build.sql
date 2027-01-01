-- Half a million invented orders. The same numbers every time, so results can be compared.
DROP SCHEMA IF EXISTS big CASCADE;
CREATE SCHEMA big;
SET search_path = big;

CREATE TABLE customers (id integer PRIMARY KEY, name text NOT NULL, referred_by integer);
INSERT INTO customers
SELECT n, 'Customer ' || n, CASE WHEN n % 10 = 0 THEN n / 10 END FROM generate_series(1, 20000) AS n;

CREATE TABLE orders (
    id           integer PRIMARY KEY,
    import_id    integer NOT NULL,
    order_ref    text NOT NULL,
    customer_id  integer NOT NULL,
    cents        integer NOT NULL,
    status       text NOT NULL,
    ordered_at   timestamptz NOT NULL
);
-- Two years of orders. 7919 is prime, so customers and amounts are spread out without being random.
INSERT INTO orders
SELECT n, n / 1000 + 1, 'B-' || n, (n::bigint * 7919 % 20000) + 1, (n::bigint * 7919 % 50000) + 100,
       CASE WHEN n % 50 = 0 THEN 'refunded' WHEN n % 400 = 1 THEN 'waiting' ELSE 'paid' END,
       timestamptz '2025-01-01 00:00+00' + n * interval '126 seconds'
FROM generate_series(1, 500000) AS n;
CREATE INDEX orders_ordered_at ON orders (ordered_at);
CREATE INDEX orders_status ON orders (status);

-- Import 42 was loaded a second time, as import 900. Three of the copies have been refunded since.
INSERT INTO orders
SELECT 600000 + id, 900, order_ref, customer_id, cents,
       CASE WHEN id IN (41003, 41007, 41011) THEN 'refunded' ELSE status END, ordered_at
FROM orders WHERE import_id = 42;

VACUUM ANALYZE customers;
VACUUM ANALYZE orders;
