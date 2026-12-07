-- Share of completed runs per workflow that needed at least one rerun.
-- Built by dbt from stg_runs: see README, "Running it".

SELECT
    workflow,
    count(*)                                         AS runs,
    count(*) FILTER (WHERE run_attempt > 1)          AS reruns,
    round(100.0 * count(*) FILTER (WHERE run_attempt > 1) / count(*), 1) AS rerun_percentage
FROM {{ ref('stg_runs') }}
WHERE status = 'completed'
GROUP BY workflow
ORDER BY rerun_percentage DESC