-- Report:  "Finance has a different total from the dashboard."
-- Cause:   The dashboard adds up every row, including second copies and refunds.
-- Fix:     Agree on one definition of "sales", then show how the two numbers
--          connect so nobody has to take it on trust.
-- Check:   The first copy is the one that counts. If only a later copy was refunded, this
--          misses it, so compare the copies before quoting the number.
WITH ranked AS (
    SELECT
        amount_cents,
        status,
        ROW_NUMBER() OVER (PARTITION BY order_ref ORDER BY import_id, id) AS copy_no
    FROM orders
)
SELECT
    SUM(amount_cents)                                                              AS dashboard_total,
    SUM(CASE WHEN copy_no > 1 THEN amount_cents ELSE 0 END)                        AS second_copies,
    SUM(CASE WHEN copy_no = 1 AND status = 'refunded' THEN amount_cents ELSE 0 END) AS refunds,
    SUM(CASE WHEN copy_no = 1 AND status <> 'refunded' THEN amount_cents ELSE 0 END) AS correct_total
FROM ranked;
