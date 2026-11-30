"""Refresh the contribution chart using GitHub GraphQL and the Python standard library."""

from datetime import date, datetime, timedelta, timezone
from html import escape
import json
import os
from pathlib import Path
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET


CALENDAR_QUERY = """
query Calendar($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}
"""

LEVELS = {
    "NONE": "#292929",
    "FIRST_QUARTILE": "#664015",
    "SECOND_QUARTILE": "#a96916",
    "THIRD_QUARTILE": "#d78b18",
    "FOURTH_QUARTILE": "#ffa116",
}


def graphql(query, variables, token):
    request = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "github-profile-chart-updater",
        },
    )
    for attempt in range(3):
        try:
            with urlopen(request, timeout=30) as response:
                payload = json.load(response)
            break
        except HTTPError as error:
            if attempt == 2 or (error.code != 429 and error.code < 500):
                raise RuntimeError(f"GitHub API returned HTTP {error.code}") from None
        except (URLError, TimeoutError):
            if attempt == 2:
                raise RuntimeError("GitHub API unavailable after three attempts") from None
        time.sleep(2 ** attempt)
    if payload.get("errors"):
        messages = "; ".join(item["message"] for item in payload["errors"])
        raise RuntimeError(f"GitHub GraphQL error: {messages}")
    user = payload.get("data", {}).get("user")
    if not user:
        raise RuntimeError("GitHub did not return the requested user")
    return user


def collect_stats(owner, token, now):
    # A 365-day window stays within GraphQL's one-year limit, including leap years.
    first_date = now.date() - timedelta(days=364)
    calendar = graphql(
        CALENDAR_QUERY,
        {"login": owner, "from": first_date.isoformat() + "T00:00:00Z",
         "to": now.isoformat().replace("+00:00", "Z")},
        token,
    )["contributionsCollection"]["contributionCalendar"]
    return calendar


def text(x, y, value, size=16, color="#dcdcdc", weight="400", mono=False):
    family = "Consolas, monospace" if mono else "Segoe UI, Arial, sans-serif"
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" '
            f'font-size="{size}" font-weight="{weight}">{escape(str(value))}</text>')


def panel(height, label, elements):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {height}" role="img" aria-label="{escape(label, quote=True)}">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#101010"/><stop offset=".55" stop-color="#1b1b1b"/><stop offset="1" stop-color="#181818"/></linearGradient>
  <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#404040" stroke-opacity=".25"/></pattern>
</defs>
<rect width="1200" height="{height}" rx="24" fill="url(#bg)"/>
<rect width="1200" height="{height}" rx="24" fill="url(#grid)"/>
{''.join(elements)}
</svg>
'''


def render_contributions(calendar, updated):
    weeks = calendar["weeks"]
    days = [day for week in weeks for day in week["contributionDays"]]
    if not days:
        raise ValueError("GitHub returned an empty contribution calendar")
    dates = sorted(date.fromisoformat(day["date"]) for day in days)
    total = int(calendar["totalContributions"])
    elements = [
        text(45, 57, "Contribution signal", 31, "#f0f0f0", "750"),
        text(45, 89, f"{dates[0]} — {dates[-1]} / UPDATED {updated} UTC", 14, "#a8a8a8", mono=True),
        text(45, 173, f"{total:,}", 40, "#ffa116", "800"),
        text(46, 201, "contributions", 15),
    ]
    pitch = min(17, 910 / len(weeks))
    last_month_x = -100
    for column, week in enumerate(weeks):
        x = 235 + column * pitch
        for day in week["contributionDays"]:
            day_date = date.fromisoformat(day["date"])
            count = int(day["contributionCount"])
            if count < 0:
                raise ValueError("Contribution counts cannot be negative")
            if day_date.day <= 7 and x - last_month_x >= 42:
                elements.append(text(round(x), 116, day_date.strftime("%b"), 13, "#a8a8a8", mono=True))
                last_month_x = x
            y = 132 + (day_date.isoweekday() % 7) * 18
            fill = LEVELS[day["contributionLevel"]]
            elements.append(
                f'<rect x="{x:.2f}" y="{y}" width="13" height="13" rx="3" fill="{fill}">'
                f'<title>{day_date}: {count} contributions</title></rect>'
            )
    elements.append(text(45, 289, "Contribution counts follow GitHub visibility and contribution rules.", 14, "#a8a8a8"))
    elements.append(text(930, 289, "Less", 13, "#a8a8a8"))
    for index, fill in enumerate(LEVELS.values()):
        elements.append(f'<rect x="{965 + index * 18}" y="278" width="13" height="13" rx="3" fill="{fill}"/>')
    elements.append(text(1065, 289, "More", 13, "#a8a8a8"))
    return panel(337, f"GitHub contribution calendar; {total} contributions; updated {updated}", elements)


def update_charts(owner, token, output_dir, now=None):
    now = now or datetime.now(timezone.utc)
    calendar = collect_stats(owner, token, now)
    updated = now.date().isoformat()
    files = {
        "contributions.svg": render_contributions(calendar, updated),
    }
    # Validate the SVG before replacing the checked-in chart.
    for content in files.values():
        ET.fromstring(content)
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, content in files.items():
        temporary = output_dir / (name + ".tmp")
        temporary.write_text(content, encoding="utf-8", newline="\n")
        temporary.replace(output_dir / name)
    print(f"Updated the contribution chart for {owner}.")


if __name__ == "__main__":
    owner = os.environ.get("PROFILE_OWNER") or os.environ.get("GITHUB_REPOSITORY_OWNER")
    token = os.environ.get("GH_TOKEN")
    if not owner or not token:
        raise SystemExit("PROFILE_OWNER (or GITHUB_REPOSITORY_OWNER) and GH_TOKEN are required")
    update_charts(
        owner, token,
        Path(__file__).resolve().parents[1] / "assets",
    )
