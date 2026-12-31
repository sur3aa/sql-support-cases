-- Report:  "Monday's sales have doubled."
-- Cause:   The same file was imported twice.
-- Fix:     Remove the rows from the second import after checking them with the
--          owner of the data, then add a unique rule on order_ref.
SELECT
    order_ref,
    COUNT(*)        AS copies,
    MIN(import_id)  AS first_import,
    MAX(import_id)  AS last_import
FROM orders
GROUP BY order_ref
HAVING COUNT(*) > 1
ORDER BY order_ref;
