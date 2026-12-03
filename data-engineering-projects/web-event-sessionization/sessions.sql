WITH previous AS (
    SELECT *, LAG(event_minute) OVER (
        PARTITION BY visitor_id ORDER BY event_minute, event_id
    ) AS previous_minute
    FROM events
), boundaries AS (
    SELECT *, CASE WHEN previous_minute IS NULL
        OR event_minute - previous_minute >= 30 THEN 1 ELSE 0 END AS new_session
    FROM previous
), numbered AS (
    SELECT *, SUM(new_session) OVER (
        PARTITION BY visitor_id ORDER BY event_minute, event_id ROWS UNBOUNDED PRECEDING
    ) AS session_number
    FROM boundaries
)
SELECT visitor_id, session_number, MIN(event_minute) AS started_minute,
       MAX(event_minute) AS ended_minute, COUNT(*) AS event_count,
       SUM(CASE WHEN event_type = 'signup' THEN 1 ELSE 0 END) AS signup_count
FROM numbered GROUP BY visitor_id, session_number
ORDER BY visitor_id, session_number;
