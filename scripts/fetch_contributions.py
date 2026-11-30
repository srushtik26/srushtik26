"""
Fetch and compute real GitHub contribution analytics for srushtik26.

Sources:
  - https://github.com/users/{username}/contributions (public contribution calendar HTML)
  - https://api.github.com/users/{username} (public repository count)
  - Optional local HTML fallback (--html-file) for offline/sandboxed parsing.

Writes normalized JSON to data/contributions.json.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
import urllib.error
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("fetch_contributions")

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUT = ROOT / "data" / "contributions.json"
DEFAULT_USERNAME = os.environ.get("GITHUB_USERNAME", "srushtik26")


def _http_get(url: str, token: str | None = None) -> str:
    headers = {
        "User-Agent": "srushtik26-profile-readme-generator/1.0",
        "Accept": "text/html,application/json;q=0.9,*/*;q=0.8",
    }
    if token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read().decode("utf-8", errors="replace")


def parse_contributions_html(html_text: str) -> list[dict]:
    """Parse GitHub's contribution calendar HTML into sorted daily records."""
    cells = re.findall(
        r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="(contribution-day-component-[^"]+)"[^>]*data-level="(\d+)"',
        html_text,
    )
    tooltips = dict(
        re.findall(r'for="(contribution-day-component-[^"]+)"[^>]*>([^<]+)</tool-tip>', html_text)
    )

    days: list[dict] = []
    for dt_str, comp_id, lvl_str in cells:
        tip = tooltips.get(comp_id, "").strip()
        m = re.match(r"(\d+)\s+contribution", tip)
        count = int(m.group(1)) if m else 0
        days.append({"date": dt_str, "count": count, "level": int(lvl_str)})

    days.sort(key=lambda d: d["date"])
    return days


def compute_metrics(days: list[dict], public_repos: int, username: str) -> dict:
    """Compute verified contribution totals, streaks, active days, busiest day, and monthly bars."""
    if not days:
        raise ValueError("No contribution days were parsed from the GitHub calendar.")

    total = sum(d["count"] for d in days)
    active_days = sum(1 for d in days if d["count"] > 0)

    # Longest streak
    longest_streak = 0
    longest_start = ""
    longest_end = ""
    cur_run = 0
    run_start = ""
    prev_dt: date | None = None

    for d in days:
        dt = date.fromisoformat(d["date"])
        if d["count"] > 0:
            if prev_dt is not None and (dt - prev_dt) == timedelta(days=1) and cur_run > 0:
                cur_run += 1
            else:
                cur_run = 1
                run_start = d["date"]
            if cur_run > longest_streak:
                longest_streak = cur_run
                longest_start = run_start
                longest_end = d["date"]
        else:
            cur_run = 0
        prev_dt = dt

    # Current streak (walk backwards from latest day; allow today = 0 if yesterday > 0)
    current_streak = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx]["count"] == 0:
        idx -= 1
    while idx >= 0 and days[idx]["count"] > 0:
        current_streak += 1
        idx -= 1

    # Busiest day
    busiest = max(days, key=lambda d: (d["count"], d["date"]))

    # Monthly aggregation (ordered chronologically, keep latest 12 months)
    monthly_map: dict[str, int] = defaultdict(int)
    for d in days:
        ym = d["date"][:7]
        monthly_map[ym] += d["count"]
    sorted_months = sorted(monthly_map.items())[-12:]
    monthly = []
    for ym, cnt in sorted_months:
        dt_obj = datetime.strptime(ym + "-01", "%Y-%m-%d")
        monthly.append({"month": ym, "label": dt_obj.strftime("%b"), "count": cnt})

    busiest_month = max(monthly, key=lambda m: m["count"]) if monthly else {"month": "", "label": "", "count": 0}

    return {
        "username": username,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "date_range": {"start": days[0]["date"], "end": days[-1]["date"]},
        "public_repos": public_repos,
        "total_contributions": total,
        "active_days": active_days,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "longest_streak_range": {"start": longest_start, "end": longest_end},
        "busiest_day": {"date": busiest["date"], "count": busiest["count"]},
        "busiest_month": busiest_month,
        "monthly": monthly,
        "days": days,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch real GitHub contribution data.")
    parser.add_argument("--username", default=DEFAULT_USERNAME)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--html-file", type=Path, default=None, help="Optional local contributions HTML file")
    parser.add_argument("--user-json", type=Path, default=None, help="Optional local GitHub user JSON file")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN")

    if args.html_file and args.html_file.exists():
        logger.info("Reading local contributions HTML from %s", args.html_file)
        contrib_html = args.html_file.read_text(encoding="utf-8", errors="replace")
    else:
        url = f"https://github.com/users/{args.username}/contributions"
        logger.info("Fetching %s", url)
        contrib_html = _http_get(url, token=token)

    public_repos = 20
    if args.user_json and args.user_json.exists():
        user_data = json.loads(args.user_json.read_text(encoding="utf-8", errors="replace"))
        public_repos = int(user_data.get("public_repos", public_repos))
    else:
        try:
            user_raw = _http_get(f"https://api.github.com/users/{args.username}", token=token)
            public_repos = int(json.loads(user_raw).get("public_repos", public_repos))
        except (urllib.error.URLError, ValueError, KeyError) as exc:
            logger.warning("Could not fetch user profile metadata (%s); retaining fallback repo count %d", exc, public_repos)

    days = parse_contributions_html(contrib_html)
    payload = compute_metrics(days, public_repos=public_repos, username=args.username)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    logger.info(
        "Saved %s — total=%d, active_days=%d, current_streak=%d, longest_streak=%d, busiest=%s (%d)",
        args.output,
        payload["total_contributions"],
        payload["active_days"],
        payload["current_streak"],
        payload["longest_streak"],
        payload["busiest_day"]["date"],
        payload["busiest_day"]["count"],
    )


if __name__ == "__main__":
    main()
