"""Pull the contribution calendar and language bytes into assets/contributions.json.

Separate from sync_results.py on purpose: a GitHub API hiccup should not stop
the research figures from redrawing, and vice versa.

Needs a GITHUB_TOKEN in the environment, or an authenticated gh CLI.

    python3 assets/sync_contributions.py && python3 assets/make_assets.py
"""

import json
import os
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

USER = "ridhungujja"
OUT = Path(__file__).parent / "contributions.json"

# Iterations of a project that already appears under another name, plus this
# repo. Matching the profile repo by an explicit name rather than by `USER`:
# when it was renamed to ridhungujjaWAIT the old `USER` test stopped matching
# and the generator quietly started counting its own source as Python.
EXCLUDE = {"podium.2", "podium-1.0", "ridhungujja", "ridhungujjaWAIT"}

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount weekday } }
      }
    }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      nodes {
        name
        languages(first: 20, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


def token():
    t = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if t:
        return t
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        raise SystemExit("need a GITHUB_TOKEN in the environment or an authenticated gh CLI")


def main():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token()}",
                 "Content-Type": "application/json",
                 "User-Agent": f"{USER}-profile-readme"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            body = json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"github api returned {e.code}: {e.read().decode()[:200]}")
    if "errors" in body:
        raise SystemExit(f"graphql errors: {body['errors']}")

    user = body["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = [[{"date": d["date"], "count": d["contributionCount"]}
              for d in w["contributionDays"]] for w in cal["weeks"]]
    if not weeks:
        raise SystemExit("contribution calendar came back empty")

    totals, colors = {}, {}
    repos = [r for r in user["repositories"]["nodes"] if r["name"] not in EXCLUDE]
    for repo in repos:
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            totals[n] = totals.get(n, 0) + e["size"]
            colors[n] = e["node"]["color"] or "#8b949e"
    languages = [{"name": n, "bytes": b, "color": colors[n]}
                 for n, b in sorted(totals.items(), key=lambda kv: -kv[1])]

    # No timestamp field: the dates in the calendar already move every day, so
    # this file changes on its own when there is something to change.
    OUT.write_text(json.dumps({
        "total": cal["totalContributions"],
        "commits": user["contributionsCollection"]["totalCommitContributions"],
        "repos": len(repos),
        "weeks": weeks,
        "languages": languages,
    }, indent=1), encoding="utf-8")
    print(f"wrote {OUT.name}: {cal['totalContributions']:,} contributions, "
          f"{len(languages)} languages over {len(repos)} repos")


if __name__ == "__main__":
    main()
