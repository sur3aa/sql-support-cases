-- Report:  "Opening one customer takes as long as opening the whole list."
-- Cause:   Nothing helps find the orders of one customer, so all of them are read
--          to show the last ten.
-- Fix:     An index in the order the page needs: the customer, then the newest first.
--          Postgres can walk straight to the ten rows and has nothing left to sort.
-- Cost:    Every new order now has one more index to update. CONCURRENTLY keeps
--          the table open for writing while the index is built.

-- @before
SELECT order_ref, cents, status FROM orders WHERE customer_id = 777 ORDER BY ordered_at DESC, id DESC LIMIT 10;

-- @change
CREATE INDEX CONCURRENTLY orders_by_customer ON orders (customer_id, ordered_at DESC, id DESC);

-- @after
SELECT order_ref, cents, status FROM orders WHERE customer_id = 777 ORDER BY ordered_at DESC, id DESC LIMIT 10;
