"""Read profile metrics via gh. Use the public profile repo's GITHUB_TOKEN
for publication because the contribution calendar reflects viewer access.
"""

import json
import subprocess
from datetime import date, datetime, timedelta


QUERY = """
query {
  user(login: "Mahaveerjain-18") {
    repositories(first: 1, ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    contributionsCollection {
      startedAt
      endedAt
      contributionCalendar {
        totalContributions
        weeks { firstDay contributionDays { date contributionCount } }
      }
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
    """Return public metrics, GitHub's rolling profile year and the last 12 weeks."""
    response = json.loads(subprocess.check_output([
        "gh", "api", "graphql", "-f", f"query={QUERY}",
    ], timeout=60))
    if response.get("errors") or not response.get("data"):
        raise RuntimeError("GitHub returned an incomplete activity response")

    data = response["data"]
    user = data["user"]
    collection = user["contributionsCollection"]
    calendar = collection["contributionCalendar"]
    year = sorted(
        (day["date"], day["contributionCount"])
        for week in calendar["weeks"] for day in week["contributionDays"]
    )
    # GitHub aligns the graph to Sunday in the profile's local time. The UTC
    # timestamps may fall on different dates. Round the span to allow for DST.
    span = datetime.fromisoformat(collection["endedAt"]) - datetime.fromisoformat(collection["startedAt"])
    if len(year) < 52 * 7 or len(year) != round(span / timedelta(days=1)):
        raise RuntimeError("Incomplete GitHub contribution calendar")
    start = date.fromisoformat(calendar["weeks"][0]["firstDay"])
    if start.weekday() != 6:
        raise RuntimeError("Expected a Sunday-aligned GitHub calendar")
    for i, (iso, count) in enumerate(year):
        if iso != str(start + timedelta(days=i)) or type(count) is not int or count < 0:
            raise RuntimeError("Invalid GitHub contribution date or count")
    if sum(count for _, count in year) != calendar["totalContributions"]:
        raise RuntimeError("Daily counts do not match GitHub's contribution total")
    return {
        "repos": user["repositories"]["totalCount"],
        "prs": data["prs"]["issueCount"],
        "merged": data["merged"]["issueCount"],
        "days": year[-84:],
        "year": year,
    }
