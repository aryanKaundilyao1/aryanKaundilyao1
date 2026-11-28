
import json
from pathlib import Path
from datetime import date, timedelta

data = json.loads(Path("contributions.json").read_text())

calendar = data["data"]["user"][
    "contributionsCollection"
]["contributionCalendar"]

total = calendar["totalContributions"]

days = {
    date.fromisoformat(d["date"]): d["contributionCount"]
    for week in calendar["weeks"]
    for d in week["contributionDays"]
    if date.fromisoformat(d["date"]) <= date.today()
}

dates = sorted(days)
active = sum(v > 0 for v in days.values())

longest = running = 0

for day in dates:
    running = running + 1 if days[day] > 0 else 0
    longest = max(longest, running)

cursor = date.today()

if not days.get(cursor, 0):
    cursor -= timedelta(days=1)

current = 0

while days.get(cursor, 0) > 0:
    current += 1
    cursor -= timedelta(days=1)

Path("dist").mkdir(exist_ok=True)

metrics = [
    ("Total Contributions", total),
    ("Current Streak", current),
    ("Longest Streak", longest),
    ("Active Days", active)
]

items = ""

for i, (label, value) in enumerate(metrics):
    x = 125 + i * 250
    items += f"""
    <text x="{x}" y="100" font-size="36"
          font-weight="bold" fill="#ffffff">
        {value:,}
    </text>
    <text x="{x}" y="135" font-size="16"
          fill="#00e5d1">
        {label}
    </text>
    """

stats = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="1000" height="200"
     viewBox="0 0 1000 200">

<rect width="1000" height="200"
      rx="12" fill="#0d1117"/>

<g font-family="Arial, sans-serif"
   text-anchor="middle">

<text x="500" y="35" font-size="23"
      font-weight="bold" fill="#00e5d1">
    GitHub Contribution Statistics
</text>

{items}

<text x="500" y="178" font-size="13"
      fill="#8b949e">
    Last 12 months | Automatically updated
</text>

</g>
</svg>
"""

Path("dist/contribution-stats.svg").write_text(stats)

# Contribution activity graph

weekly = [
    sum(days[d] for d in dates[i:i+7])
    for i in range(0, len(dates), 7)
]

peak = max(weekly + [1])

points = [
    (
        60 + i * 890 / max(len(weekly)-1, 1),
        260 - value / peak * 180
    )
    for i, value in enumerate(weekly)
]

line = " ".join(
    f"{x:.2f},{y:.2f}" for x, y in points
)

area = f"60,260 {line} 950,260"

grid = ""

for i in range(5):
    y = 260 - i * 45
    value = round(peak * i / 4)

    grid += f"""
    <line x1="60" y1="{y}"
          x2="950" y2="{y}"
          stroke="#30363d"
          stroke-dasharray="4 4"/>
    <text x="45" y="{y+4}"
          fill="#8b949e" font-size="12"
          text-anchor="end">{value}</text>
    """

labels = ""

for i in range(0, len(weekly), 4):
    x = points[i][0]
    month = dates[i*7].strftime("%b")

    labels += f"""
    <text x="{x}" y="285"
          fill="#8b949e" font-size="12"
          text-anchor="middle">{month}</text>
    """

graph = f"""
<svg xmlns="http://www.w3.org/2000/svg"
     width="1000" height="330"
     viewBox="0 0 1000 330">

<defs>
    <linearGradient id="area"
                    x1="0%" y1="0%"
                    x2="0%" y2="100%">
        <stop offset="0%"
              stop-color="#00e5d1"
              stop-opacity="0.4"/>
        <stop offset="100%"
              stop-color="#00e5d1"
              stop-opacity="0.02"/>
    </linearGradient>
</defs>

<rect width="1000" height="330"
      rx="12" fill="#0d1117"/>

<g font-family="Arial, sans-serif">

<text x="500" y="35"
      text-anchor="middle"
      font-size="23" font-weight="bold"
      fill="#00e5d1">
    Contribution Activity
</text>

{grid}

<polygon points="{area}" fill="url(#area)"/>

<polyline points="{line}"
          fill="none"
          stroke="#00e5d1"
          stroke-width="3"
          stroke-linejoin="round"
          stroke-linecap="round"/>

{labels}

<text x="500" y="315"
      text-anchor="middle"
      font-size="13" fill="#8b949e">
    {total:,} contributions | Weekly activity
</text>

</g>
</svg>
"""

Path("dist/contribution-activity.svg").write_text(graph)

print("Total contributions:", total)
print("Current streak:", current)
print("Longest streak:", longest)
print("Active days:", active)
print("Analytics generated successfully.")
