SELECT
    workflow,
    count(*)                                         AS runs,
    count(*) FILTER (WHERE run_attempt > 1)          AS reruns,
    round(100.0 * count(*) FILTER (WHERE run_attempt > 1) / count(*), 1) AS rerun_percentage
FROM runs
WHERE status = 'completed'
GROUP BY workflow
ORDER BY rerun_percentage DESC;