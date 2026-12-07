-- ci_health_dbt/models/marts/failure_rate_by_workflow.sql
-- Built by dbt from stg_runs: see README, "Running it".

-- Failure rate = failed runs / all completed runs (incl. cancelled and skipped).
-- Reason for that definition of failure rate: simple & reflects all CI activity that finished.
-- Trade-off: cancelled runs (e.g. auto-cancelled when a newer push supersedes them)
-- and skipped runs dilute the rate, so it understates how often runs that actually executed
-- failed, and workflows with lots of cancellations look healthier than they are.

-- Alternative: denominator = success + failure only ("of runs that ran to a
-- result, how many failed?"). Check: SELECT conclusion, count(*) FROM {{ ref('stg_runs') }} GROUP BY 1;

SELECT
    repo,
    workflow,
    count(*)                                         AS runs,
    count(*) FILTER (WHERE conclusion = 'failure')   AS failures,
    round(100.0 * count(*) FILTER (WHERE conclusion = 'failure') / count(*), 1) AS failure_percentage
FROM {{ ref('stg_runs') }}
WHERE status = 'completed'
GROUP BY repo, workflow
ORDER BY repo, failure_percentage DESC