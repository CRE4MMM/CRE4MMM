import json
import os
import urllib.request

USER = os.environ.get("GH_USER", "CRE4MMM")
OUT = "assets/contribution-graph.svg"
QUERY = """query($u:String!){user(login:$u){contributionsCollection{
contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"u": USER}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GITHUB_TOKEN"]},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if "errors" in body:
        raise SystemExit(body["errors"])
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    return days[-31:]


def smooth(pts):
    path = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        mid = (x1 + x2) / 2
        path += f" C{mid:.1f},{y1:.1f} {mid:.1f},{y2:.1f} {x2:.1f},{y2:.1f}"
    return path


def render(days):
    top = max(max(d["contributionCount"] for d in days), 5)
    top = (top + 4) // 5 * 5
    step = 800 / max(len(days) - 1, 1)
    pts = [(65 + i * step, 250 - d["contributionCount"] / top * 180) for i, d in enumerate(days)]
    s = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 310" font-family="Segoe UI, Arial, sans-serif">',
        '<rect width="900" height="310" rx="14" fill="#1b1622"/>',
        '<text x="450" y="38" font-size="18" font-weight="700" fill="#fff3e0" text-anchor="middle">Grafik Kontribusi (31 Hari Terakhir)</text>',
    ]
    for i in range(6):
        y = 250 - i * 36
        s.append(f'<line x1="65" y1="{y}" x2="865" y2="{y}" stroke="#342b40"/>')
        s.append(f'<text x="52" y="{y + 4}" font-size="12" fill="#a89bb8" text-anchor="end">{top * i // 5}</text>')
    for (x, _), d in zip(pts, days):
        s.append(f'<line x1="{x:.1f}" y1="70" x2="{x:.1f}" y2="250" stroke="#2a2234"/>')
        s.append(f'<text x="{x:.1f}" y="270" font-size="11" fill="#a89bb8" text-anchor="middle">{int(d["date"][-2:])}</text>')
    # Animasi: garis dan titik muncul dari kiri ke kanan, lalu berulang
    s.append(
        '<clipPath id="reveal"><rect x="55" y="55" width="820" height="210">'
        '<animate attributeName="width" values="0;820;820" keyTimes="0;0.6;1" '
        'dur="6s" repeatCount="indefinite"/></rect></clipPath>'
    )
    s.append('<g clip-path="url(#reveal)">')
    s.append(f'<path d="{smooth(pts)}" fill="none" stroke="#39d353" stroke-width="3"/>')
    s += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#fff3e0"/>' for x, y in pts]
    s.append("</g>")
    s.append('<text x="450" y="296" font-size="12" fill="#a89bb8" text-anchor="middle">Tanggal</text>')
    s.append("</svg>")
    return "\n".join(s)


if __name__ == "__main__":
    svg = render(fetch())
    os.makedirs("assets", exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(svg)
