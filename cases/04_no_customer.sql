-- Report:  "The customer report total is lower than the orders total."
-- Cause:   An order points to a customer that doesn't exist, so the report's
--          INNER JOIN silently leaves it out.
-- Fix:     Correct the customer on the order, then add a foreign key so it
--          can't happen again.
SELECT
    o.order_ref,
    o.customer_id  AS unknown_customer_id,
    o.amount_cents
FROM orders AS o
LEFT JOIN customers AS c
    ON c.id = o.customer_id
WHERE c.id IS NULL
ORDER BY o.order_ref;
