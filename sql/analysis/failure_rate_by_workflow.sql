-- sql/analysis/failure_rate_by_workflow.sql

-- Order of operation: 
-- 1. fetch new data with Python
-- 2. run .read `sql/staging/staging_runs.sql` to rebuild `runs`
-- 3. Then, run any analysis query e.g. `.read sql/analysis/failure_rate_by_workflow.sql`
SELECT
    repo,
    workflow,
    count(*)                                         AS runs,
    count(*) FILTER (WHERE conclusion = 'failure')   AS failures,
    round(100.0 * count(*) FILTER (WHERE conclusion = 'failure') / count(*), 1) AS failure_percentage
FROM runs
WHERE status = 'completed'
GROUP BY repo, workflow
ORDER BY repo, failure_percentage DESC;