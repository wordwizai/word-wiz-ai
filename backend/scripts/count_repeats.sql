-- How many accounts have read the same phonics pattern more than once?
--
-- Read-only: one SELECT that returns counts and no account's data. Written for
-- MySQL 8 (production). scripts/reading_improvement.py runs this same file and
-- hides counts from 1 to 9. If you run it by hand, don't share counts that small.
--
-- A try is a pattern session with at least one saved reading, dated by its first
-- reading. The gap is from the first try at a pattern to the second. Try-mode
-- guests and accounts that own a class are left out. Parents and testers who
-- read aloud themselves can't be told apart from children, so these are
-- accounts and not children. Put your own test accounts' ids in the NOT IN list.
WITH tries AS (
    SELECT s.user_id, p.pattern_slug, s.id AS session_id,
           UNIX_TIMESTAMP(MIN(f.created_at)) AS started
    FROM pattern_sessions p
    JOIN sessions s ON s.id = p.session_id
    JOIN users u ON u.id = s.user_id
    JOIN feedback_entries f ON f.session_id = s.id
    WHERE u.is_guest = 0
      AND u.id NOT IN (0)
      AND NOT EXISTS (SELECT 1 FROM classes c WHERE c.teacher_id = u.id)
    GROUP BY s.user_id, p.pattern_slug, s.id
),
numbered AS (
    SELECT user_id, pattern_slug, started,
           ROW_NUMBER() OVER (PARTITION BY user_id, pattern_slug ORDER BY started, session_id) AS try_number
    FROM tries
),
patterns_read AS (
    SELECT a.user_id, (b.started - a.started) / 3600.0 AS gap_hours
    FROM numbered a
    LEFT JOIN numbered b
           ON b.user_id = a.user_id AND b.pattern_slug = a.pattern_slug AND b.try_number = 2
    WHERE a.try_number = 1
)
SELECT COUNT(DISTINCT user_id) AS `accounts that read any pattern`,
       COUNT(DISTINCT CASE WHEN gap_hours IS NOT NULL THEN user_id END) AS `accounts that repeated a pattern`,
       COUNT(DISTINCT CASE WHEN gap_hours >= 12 THEN user_id END) AS `accounts that repeated one 12+ hours later`,
       COUNT(DISTINCT CASE WHEN gap_hours >= 168 THEN user_id END) AS `accounts that repeated one 7+ days later`,
       COUNT(gap_hours) AS `account-pattern pairs that were repeated`
FROM patterns_read
