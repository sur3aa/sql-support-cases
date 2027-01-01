-- Report:  "The daily report used to open at once. Now I go and make coffee."
-- Cause:   There is an index on ordered_at, but the query wraps the column in a
--          function. Postgres would have to work the function out for every row,
--          so it reads all of them. It was fine when the table was small.
-- Fix:     Leave the column alone and do the sums on the other side.
--          The day is a Melbourne day, daylight saving included.

-- @before
SELECT count(*), sum(cents) FROM orders
WHERE (ordered_at AT TIME ZONE 'Australia/Melbourne')::date = date '2026-06-02';

-- @after
SELECT count(*), sum(cents) FROM orders
WHERE ordered_at >= timestamp '2026-06-02' AT TIME ZONE 'Australia/Melbourne'
  AND ordered_at <  timestamp '2026-06-03' AT TIME ZONE 'Australia/Melbourne';
