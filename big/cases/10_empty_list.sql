-- Report:  "The list of customers who never referred anybody is empty. That can't be right."
-- Cause:   Most customers weren't referred, so referred_by is NULL for them. "5 is not in
--          (1, 2, NULL)" isn't true, it's unknown, because that NULL might be a 5.
--          One NULL in the list is enough to empty the whole answer.
-- Fix:     NOT EXISTS asks the question that was meant.
-- Differs: The answers are meant to be different here. The first one is the fault.

-- @before
SELECT count(*) FROM customers WHERE id NOT IN (SELECT referred_by FROM customers);

-- @after
SELECT count(*) FROM customers AS c WHERE NOT EXISTS (SELECT FROM customers AS r WHERE r.referred_by = c.id);
