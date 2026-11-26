import json
import requests
import os
import logging
import time
from datetime import datetime, timezone
from pathlib import Path

API_ROOT = "https://api.github.com"

logger = logging.getLogger(__name__) # each log line shows the file it came from

def make_run_directory(repo: str) -> Path:
    """Create a timestamped folder for one fetch, e.g. data/raw/duckdb__dbt-duckdb/2026-11-25_18-44-00Z/"""
    dir_timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d_%H-%M-%SZ")
    fetch_dir = Path("data/raw") / repo.replace("/", "_") / dir_timestamp
    fetch_dir.mkdir(parents=True, exist_ok=True)
    return fetch_dir

def save_page(page_data: dict, fetch_dir: Path, page: int) -> Path:
    """Save one API response exactly as received."""
    path = fetch_dir / f"page_{page:03d}.json"
    with path.open("w") as file:
        json.dump(page_data, file, indent=2)
    return path

def fetch_pipeline_runs(repo: str, token: str) -> list[dict]:
    # API call config
    url = f"{API_ROOT}/repos/{repo}/actions/runs"  #"https://api.github.com/repos/duckdb/dbt-duckdb/actions/runs"
    headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
    params = {"per_page": 100}
    timeout = 30 # mitigates requests just waiting indefinitely if the server doesn't respond (default behaviour)

    fetched_runs = []
    expected_total_runs = None
    page = 1
    fetch_dir = make_run_directory(repo)


    logger.info("fetching runs from Github API")
    # Get repo pipeline runs, handling pagination
    start = time.perf_counter()
    while url:
        response = requests.get(url=url, headers=headers, params=params, timeout=timeout)
        response.raise_for_status() # fail early with clear error (e.g. bad token/wrong URL)
        data = response.json()

        # Set total runs 
        if expected_total_runs is None:
            expected_total_runs = data["total_count"]

        save_page(data, fetch_dir, page) # save raw page, unchanged
        fetched_runs.extend(data["workflow_runs"])
        logger.info("page %d: %d of %d", page, len(fetched_runs), expected_total_runs)

        url = response.links.get("next", {}).get("url")
        params = None # the “next” URL already includes the query string so don't need to send them twice
        page += 1

    elapsed = time.perf_counter() - start
    logger.info("fetched %d runs in %.1fs", len(fetched_runs), elapsed)
    # Proactive monitoring (rate limits)
    # TODO: turn this into proper handling once fetching JOB vs run details (will get through requests more quickly)
    logger.info("rate limit left: %s", response.headers.get('x-ratelimit-remaining'))

    # Equality check
    if len(fetched_runs) == expected_total_runs:
        logger.info("total check OK: fetched all %d runs", expected_total_runs)
    else:
        logger.warning("total check MISMATCH: fetched %d, expected %d",
                        len(fetched_runs), expected_total_runs)

    # Duplicates check
    duplicate_count = len(fetched_runs) - len(unique_ids)
    unique_ids = {run["id"] for run in fetched_runs}
    if len(unique_ids) == len(fetched_runs):
        logger.info("duplicates check OK: no duplicate run ids")
    else:
        logger.warning("duplicates check: found %d duplicate run ids", duplicate_count)

    return fetched_runs

# temporary entry point! Move to cli.py once ready to expand & establish the coordinator file
if __name__ == "__main__":
    from ci_health.log_config import setup_logging
    setup_logging()
    token = os.environ["GITHUB_CI_HEALTH_TOKEN"]
    repo = "duckdb/dbt-duckdb"
    runs = fetch_pipeline_runs(repo, token)
    print(f"done: {len(runs)} runs")