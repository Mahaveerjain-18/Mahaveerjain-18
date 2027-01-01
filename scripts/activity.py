"""Read profile metrics via gh. Use the public profile repo's GITHUB_TOKEN
for publication because the contribution calendar reflects viewer access.
"""

import json
import subprocess
from datetime import datetime, timedelta, timezone


QUERY = """
query($from: DateTime!, $to: DateTime!) {
  user(login: "Mahaveerjain-18") {
    repositories(first: 1, ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
  prs: search(type: ISSUE, first: 1, query: "author:Mahaveerjain-18 is:pr is:public") {
    issueCount
  }
  merged: search(type: ISSUE, first: 1, query: "author:Mahaveerjain-18 is:pr is:public is:merged") {
    issueCount
  }
}
"""


def latest():
    """Return public repository and PR counts plus 84 days of calendar activity."""
    today = datetime.now(timezone.utc).date()
    start = today - timedelta(days=83)
    response = json.loads(subprocess.check_output([
        "gh", "api", "graphql", "-f", f"query={QUERY}",
        "-f", f"from={start}T00:00:00Z", "-f", f"to={today}T23:59:59Z",
    ], timeout=60))
    if response.get("errors") or not response.get("data"):
        raise RuntimeError("GitHub returned an incomplete activity response")

    data = response["data"]
    user = data["user"]
    calendar = user["contributionsCollection"]["contributionCalendar"]
    days = sorted(
        (day["date"], day["contributionCount"])
        for week in calendar["weeks"] for day in week["contributionDays"]
    )
    if [date for date, _ in days] != [str(start + timedelta(days=i)) for i in range(84)]:
        raise RuntimeError("Expected 84 consecutive GitHub contribution dates")
    return {
        "repos": user["repositories"]["totalCount"],
        "prs": data["prs"]["issueCount"],
        "merged": data["merged"]["issueCount"],
        "days": days,
    }
