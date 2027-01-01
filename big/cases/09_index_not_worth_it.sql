-- Report:  "Please add an index for the waiting orders. The worker asks for them all day."
-- Cause:   Nothing is wrong. Only 1 order in 400 is waiting, so it sounds like a slow search,
--          but Postgres walks the index on ordered_at from the oldest and soon has its 20.
-- Answer:  Say no, with the numbers. The index below does help, from under a hundred pages
--          to about twenty, but both take less than a millisecond or so. Every new order
--          would pay for it.
-- Look again if the waiting orders are ever mostly new ones. Then the walk from the oldest
--          end passes years of paid orders first, and this index is the right one.

-- @before
SELECT id, order_ref FROM orders WHERE status = 'waiting' ORDER BY ordered_at, id LIMIT 20;

-- @change
CREATE INDEX CONCURRENTLY orders_waiting ON orders (ordered_at, id) WHERE status = 'waiting';

-- @after
SELECT id, order_ref FROM orders WHERE status = 'waiting' ORDER BY ordered_at, id LIMIT 20;
