-- Report:  "An order from Tuesday is showing under Monday."
-- Cause:   Times are stored in UTC and the user reads them in Melbourne.
--          In June, Melbourne is 10 hours ahead of UTC.
-- Fix:     Convert to local time before grouping by day. Nothing is wrong with the data.
--          A fixed +10 is only right outside daylight saving. A real report
--          should use the database's time zone support.
SELECT DISTINCT
    order_ref,
    date(ordered_utc)               AS day_in_utc,
    date(ordered_utc, '+10 hours')  AS day_in_melbourne
FROM orders
WHERE date(ordered_utc) <> date(ordered_utc, '+10 hours')
ORDER BY order_ref;
