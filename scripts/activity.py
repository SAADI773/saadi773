"""Draws assets/activity.svg from GitHub's own API. Run by .github/workflows/activity.yml."""
import datetime as dt, json, os, urllib.request

USER = os.environ.get("GH_USER", "SAADI773")
QUERY = """query($u:String!){user(login:$u){followers{totalCount}
 repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
 contributionsCollection{contributionCalendar{totalContributions
  weeks{contributionDays{date contributionCount}}}}}}"""

def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GH_TOKEN"]})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    if out.get("errors"):
        raise SystemExit(out["errors"])
    return out["data"]["user"]

def streaks(counts):
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    # today with no commits yet does not break the current streak
    tail = counts[:-1] if counts and not counts[-1] else counts
    current = 0
    for c in reversed(tail):
        if not c:
            break
        current += 1
    return current, longest

def draw(user):
    cal = user["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    current, longest = streaks([d["contributionCount"] for d in days])
    stats = [(current, "Current streak (days)"), (longest, "Longest streak, past year"),
             (cal["totalContributions"], "Contributions, past year"),
             (user["repositories"]["totalCount"], "Public repos"),
             (user["followers"]["totalCount"], "Followers")]
    s = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 330" width="900" height="330" '
         'font-family="Segoe UI,Ubuntu,Helvetica,Arial,sans-serif">'
         '<rect width="900" height="330" rx="20" fill="#0d1117"/>')
    for i, (value, label) in enumerate(stats):
        x = 90 + i * 180
        s += (f'<text x="{x}" y="66" font-size="38" font-weight="800" fill="#a78bfa" text-anchor="middle">{value}</text>'
              f'<text x="{x}" y="94" font-size="13" fill="#9da7b3" text-anchor="middle">{label}</text>')
    recent = days[-30:]
    top = max([d["contributionCount"] for d in recent] + [1])
    pts = [(40 + i * 820 / max(len(recent) - 1, 1), 280 - d["contributionCount"] / top * 130)
           for i, d in enumerate(recent)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    s += ('<text x="40" y="130" font-size="14" fill="#f0f6fc">Last 30 days</text>'
          f'<polygon points="40,280 {line} {pts[-1][0]:.1f},280" fill="#7c3aed" opacity=".2"/>'
          f'<polyline points="{line}" fill="none" stroke="#22d3ee" stroke-width="3" stroke-linejoin="round" '
          'pathLength="100" stroke-dasharray="100">'
          '<animate attributeName="stroke-dashoffset" values="100;0;0" keyTimes="0;.4;1" dur="6s" repeatCount="indefinite"/></polyline>'
          f'<text x="40" y="308" font-size="12" fill="#9da7b3">{recent[0]["date"]}</text>'
          f'<text x="860" y="308" font-size="12" fill="#9da7b3" text-anchor="end">Updated {dt.date.today()}</text>')
    return s + "</svg>"

if __name__ == "__main__":
    with open("assets/activity.svg", "w") as f:
        f.write(draw(fetch()))
