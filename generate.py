"""Draws assets/activity.svg, a 3D view of the last year of GitHub contributions."""
import json, os, urllib.request
from datetime import date

USER = "sa1ffffff"
QUERY = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}"""
SHADES = [("#1b2733", "#141d27", "#10171f"), ("#0f766e", "#0b5751", "#08423d"),
          ("#14b8a6", "#0f8a7d", "#0b6a60"), ("#2dd4bf", "#1fa595", "#177f73"),
          ("#99f6e4", "#5fcfbd", "#3fa697")]


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        raise SystemExit(data["errors"])
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def longest_streak(days):
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    return best


def draw(cal):
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    top = max(days, key=lambda d: d["contributionCount"])
    peak = max(top["contributionCount"], 1)
    out = []
    dx, dy = 12.6, 4.6      # step per week
    ex, ey = -9.5, 6.2      # step per weekday
    for i, w in enumerate(weeks):
        for d in w["contributionDays"]:
            n, j = d["contributionCount"], d["weekday"]
            level = 0 if n == 0 else min(4, 1 + int(3.99 * (n / peak) ** 0.5))
            h = 2 if n == 0 else 6 + 84 * (n / peak) ** 0.6
            x, y = 100 + i * dx + j * ex, 128 + i * dy + j * ey
            a = (x, y - h)
            b = (x + dx * .86, y + dy * .86 - h)
            c = (b[0] + ex * .86, b[1] + ey * .86)
            e = (x + ex * .86, y + ey * .86 - h)
            pts = lambda *p: " ".join(f"{px:.1f},{py:.1f}" for px, py in p)
            t, r, l = SHADES[level]
            out.append(f'<polygon points="{pts(e, c, (c[0], c[1] + h), (e[0], e[1] + h))}" fill="{l}"/>'
                       f'<polygon points="{pts(c, b, (b[0], b[1] + h), (c[0], c[1] + h))}" fill="{r}"/>'
                       f'<polygon points="{pts(a, b, c, e)}" fill="{t}"/>')
    stats = [(cal["totalContributions"], "contributions"),
             (sum(1 for d in days if d["contributionCount"]), "active days"),
             (longest_streak(days), "day best streak")]
    text = "".join(
        f'<text x="{430 + k * 140}" y="66" font-size="28" font-weight="700" fill="#e6edf3">{v}</text>'
        f'<text x="{430 + k * 140}" y="87" font-size="13" fill="#8b98a5">{label}</text>'
        for k, (v, label) in enumerate(stats))
    when = date.fromisoformat(top["date"])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 860 460" width="860" height="460" role="img" '
            f'aria-label="{stats[0][0]} contributions in the last year" font-family="Segoe UI,Helvetica,Arial,sans-serif">'
            '<rect x=".5" y=".5" width="859" height="459" rx="14" fill="#0d1117" stroke="#1f3b3a"/>'
            + "".join(out) + text +
            '<text x="28" y="400" font-size="17" font-weight="600" fill="#2dd4bf">The last year on GitHub</text>'
            f'<text x="28" y="424" font-size="13" fill="#8b98a5">Busiest day: {when:%b} {when.day}, '
            f'{top["contributionCount"]} contributions</text></svg>')


if __name__ == "__main__":
    svg = draw(fetch())
    os.makedirs("assets", exist_ok=True)
    with open("assets/activity.svg", "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)
