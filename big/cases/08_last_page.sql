-- Report:  "Page 1 is quick. Page 20,000 times out."
-- Cause:   OFFSET doesn't skip rows, it reads them and throws them away. Each page
--          is slower than the one before.
-- Fix:     Remember the last row on the page and ask for what comes after it.
-- Cost:    There is no "jump to page 500" any more, only next and back.

-- @before
SELECT id, order_ref FROM orders ORDER BY id LIMIT 20 OFFSET 400000;

-- @after
SELECT id, order_ref FROM orders WHERE id > 400000 ORDER BY id LIMIT 20;
