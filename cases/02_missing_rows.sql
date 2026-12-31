-- Report:  "Order A-1006 was in the file but it isn't in the system."
-- Cause:   The import dropped a line and still said "completed".
-- Fix:     Reload the missing line, then make the import compare line counts
--          before it reports success.
SELECT
    i.file_name,
    l.line_no,
    l.order_ref,
    l.amount_cents
FROM import_lines AS l
JOIN imports AS i
    ON i.id = l.import_id
LEFT JOIN orders AS o
    ON  o.import_id = l.import_id
    AND o.order_ref = l.order_ref
WHERE o.id IS NULL
ORDER BY i.id, l.line_no;
