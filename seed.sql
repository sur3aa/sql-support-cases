-- Invented data. No real customers or companies.
INSERT INTO customers VALUES (1, 'Harbour Cafe'), (2, 'Northside Books'), (3, 'Green Lane Dental');

INSERT INTO imports VALUES
    (1, 'orders_0601.csv', '2026-06-02 01:00:00', 'completed'),
    (2, 'orders_0602.csv', '2026-06-03 01:00:00', 'completed'),
    (3, 'orders_0601.csv', '2026-06-03 02:15:00', 'completed');

INSERT INTO import_lines VALUES
    (1, 1, 'A-1001', 12000), (1, 2, 'A-1002',  4500), (1, 3, 'A-1003', 30000),
    (2, 1, 'A-1004',  8000), (2, 2, 'A-1005', 15000), (2, 3, 'A-1006',  9900), (2, 4, 'A-1007', 2500),
    (3, 1, 'A-1001', 12000), (3, 2, 'A-1002',  4500), (3, 3, 'A-1003', 30000);

INSERT INTO orders (id, import_id, order_ref, customer_id, amount_cents, status, ordered_utc) VALUES
    (1, 1, 'A-1001', 1, 12000, 'paid',     '2026-06-01 02:10:00'),
    (2, 1, 'A-1002', 2,  4500, 'paid',     '2026-06-01 05:30:00'),
    (3, 1, 'A-1003', 3, 30000, 'paid',     '2026-06-01 22:40:00'),
    (4, 2, 'A-1004', 1,  8000, 'refunded', '2026-06-02 00:20:00'),
    (5, 2, 'A-1005', 9, 15000, 'paid',     '2026-06-02 03:00:00'),
    (6, 2, 'A-1007', 2,  2500, 'paid',     '2026-06-02 23:15:00'),
    -- orders_0601.csv was loaded a second time.
    (7, 3, 'A-1001', 1, 12000, 'paid',     '2026-06-01 02:10:00'),
    (8, 3, 'A-1002', 2,  4500, 'paid',     '2026-06-01 05:30:00'),
    (9, 3, 'A-1003', 3, 30000, 'paid',     '2026-06-01 22:40:00');
