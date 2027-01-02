-- Report:  "Import 900 is import 42 again. Please take it out."
--
-- Deleting import 900 is one line, and it would be wrong: three of those copies have been
-- refunded since, so they now hold something the originals don't.
--
-- This removes only exact copies, keeps what it removes, and undoes itself if the numbers
-- aren't the ones agreed in the ticket. Run it first with ROLLBACK at the end.
BEGIN;
SET LOCAL lock_timeout = '3s';       -- give up rather than hold up the shop
SET LOCAL search_path = big;

CREATE TABLE IF NOT EXISTS removed_orders (LIKE orders, ticket text NOT NULL, removed_at timestamptz NOT NULL DEFAULT now());

WITH gone AS (
    DELETE FROM orders AS extra
    USING orders AS original
    WHERE extra.import_id = 900 AND original.import_id = 42
      AND (extra.order_ref, extra.customer_id, extra.cents, extra.status, extra.ordered_at)
        = (original.order_ref, original.customer_id, original.cents, original.status, original.ordered_at)
    RETURNING extra.*
)
INSERT INTO removed_orders SELECT gone.*, 'TICKET-1' FROM gone;

DO $$
DECLARE removed integer; kept integer; originals integer;
BEGIN
    SELECT count(*) INTO removed FROM big.removed_orders WHERE ticket = 'TICKET-1';
    SELECT count(*) INTO kept FROM big.orders WHERE import_id = 900;
    SELECT count(*) INTO originals FROM big.orders WHERE import_id = 42;
    IF (removed, kept, originals) IS DISTINCT FROM (997, 3, 1000) THEN
        RAISE EXCEPTION 'Expected 997 removed, 3 kept and 1000 originals, but got %, % and %. Nothing was changed.',
            removed, kept, originals;
    END IF;
END $$;
COMMIT;

-- The three that are left need a person to decide which status is right:
--   SELECT order_ref, import_id, status FROM big.orders WHERE order_ref IN
--     (SELECT order_ref FROM big.orders WHERE import_id = 900) ORDER BY 1, 2;
--
-- To undo:
--   WITH back AS (DELETE FROM big.removed_orders WHERE ticket = 'TICKET-1' RETURNING *)
--   INSERT INTO big.orders SELECT id, import_id, order_ref, customer_id, cents, status, ordered_at FROM back;
--
-- Undo moves the rows back and leaves no copies behind. If it left them, the next repair would
-- count them as well, find 1994 instead of 997, and refuse to run.
