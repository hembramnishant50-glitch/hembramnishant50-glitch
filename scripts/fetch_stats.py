#!/usr/bin/env python3
"""Fetch real GitHub profile & contribution stats into data/profile_stats.json.

Uses only Python stdlib and GITHUB_TOKEN (provided automatically by GitHub Actions).
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from pathlib import Path

LOGIN = os.environ.get("GH_LOGIN", "hembramnishant50-glitch")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
OUT_PATH = Path(__file__).resolve().parent.parent / "data" / "profile_stats.json"

QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    login
    createdAt
    followers { totalCount }
    following { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        name
        description
        stargazerCount
        forkCount
        url
        primaryLanguage { name color }
        languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name color }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
          }
        }
      }
    }
  }
}
"""

FEATURED_ORDER = [
    "omarchy-coppernight-theme",
    "omarchy-macchiato-core-theme",
    "omarchy-lavender-theme",
    "omarchy-midnight-ronin",
    "MetaClean",
    "omarchy-eyecare",
]


def main() -> int:
    if not TOKEN:
        print("Error: GITHUB_TOKEN environment variable is required.", file=sys.stderr)
        return 1

    payload = json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "pixel-profile-updater",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = json.loads(resp.read().decode("utf-8"))

    if "errors" in raw:
        print("GraphQL errors:", raw["errors"], file=sys.stderr)
        return 1

    u = raw["data"]["user"]
    repos = u["repositories"]["nodes"]
    total_stars = sum(r["stargazerCount"] for r in repos)
    total_forks = sum(r["forkCount"] for r in repos)

    langs: dict[str, int] = {}
    colors: dict[str, str] = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            name = e["node"]["name"]
            langs[name] = langs.get(name, 0) + e["size"]
            colors[name] = e["node"]["color"] or "#cba6f7"

    total_bytes = sum(langs.values()) or 1
    sorted_langs = sorted(langs.items(), key=lambda x: -x[1])
    top_langs = [
        {"name": k, "bytes": v, "pct": round(v / total_bytes * 100, 1), "color": colors[k]}
        for k, v in sorted_langs[:6]
    ]
    other_bytes = sum(v for _, v in sorted_langs[6:])
    if other_bytes > 0:
        top_langs.append(
            {
                "name": "Other",
                "bytes": other_bytes,
                "pct": round(other_bytes / total_bytes * 100, 1),
                "color": "#6c7086",
            }
        )

    repo_map = {r["name"]: r for r in repos}
    featured = []
    for name in FEATURED_ORDER:
        if name in repo_map:
            r = repo_map[name]
            featured.append(
                {
                    "name": r["name"],
                    "stars": r["stargazerCount"],
                    "forks": r["forkCount"],
                    "lang": r["primaryLanguage"]["name"] if r["primaryLanguage"] else "Config",
                    "url": r["url"],
                    "description": r["description"] or "",
                }
            )

    cal = u["contributionsCollection"]["contributionCalendar"]
    out = {
        "login": u["login"],
        "name": (u["name"] or "Nishant").strip(),
        "joined_year": u["createdAt"][:4],
        "followers": u["followers"]["totalCount"],
        "following": u["following"]["totalCount"],
        "repos_count": u["repositories"]["totalCount"],
        "total_stars": total_stars,
        "total_forks": total_forks,
        "total_contributions": cal["totalContributions"],
        "total_commits": u["contributionsCollection"]["totalCommitContributions"],
        "total_issues": u["contributionsCollection"]["totalIssueContributions"],
        "top_langs": top_langs,
        "featured": featured,
        "contrib_weeks": [[d["contributionCount"] for d in w["contributionDays"]] for w in cal["weeks"]],
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(f"Updated {OUT_PATH} (stars={total_stars}, commits={out['total_commits']}, contribs={out['total_contributions']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
