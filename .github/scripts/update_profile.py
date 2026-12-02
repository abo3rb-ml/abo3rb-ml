import json, os, re, urllib.request
from collections import Counter
from html import escape

USER = "abo3rb-ml"
H = {"Accept": "application/vnd.github+json", "User-Agent": "profile-updater"}
if os.environ.get("GITHUB_TOKEN"):
    H["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]

def get(url):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H)))

user = get(f"https://api.github.com/users/{USER}")
repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed")
repos = [r for r in repos if not r["fork"] and not r["archived"] and r["name"] != USER]

lines = []
for r in repos[:6]:
    desc = (r["description"] or "").strip()
    meta = " · ".join(x for x in [r["language"], f"⭐ {r['stargazers_count']}" if r["stargazers_count"] else None] if x)
    line = f"- [**{r['name']}**]({r['html_url']})"
    if desc:
        line += f" — {desc}"
    if meta:
        line += f" ({meta})"
    lines.append(line)
block = "\n".join(lines) if lines else "_Projects will appear here as I build them._"

text = open("README.md", encoding="utf-8").read()
new = re.sub(r"(<!-- PROJECTS:START -->).*?(<!-- PROJECTS:END -->)",
             lambda m: m.group(1) + "\n" + block + "\n" + m.group(2), text, flags=re.S)
if new != text:
    open("README.md", "w", encoding="utf-8").write(new)

stars = sum(r["stargazers_count"] for r in repos)
langs = Counter(r["language"] for r in repos if r["language"])
total = sum(langs.values())
rows = [("Public repos", user["public_repos"]), ("Stars earned", stars),
        ("Followers", user["followers"]), ("Member since", user["created_at"][:4])]

f = 'font-family="Segoe UI,Arial,sans-serif"'
s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="495" height="190" viewBox="0 0 495 190" role="img" aria-label="GitHub stats">',
     '<rect width="495" height="190" rx="12" fill="#14213D"/>',
     f'<text x="25" y="35" {f} font-size="18" font-weight="600" fill="#F2A33A">GitHub stats</text>',
     f'<text x="275" y="35" {f} font-size="14" font-weight="600" fill="#F2A33A">Top languages</text>']
for i, (k, v) in enumerate(rows):
    y = 75 + i * 30
    s.append(f'<text x="25" y="{y}" {f} font-size="14" fill="#F7F3E8" fill-opacity="0.8">{escape(k)}</text>')
    s.append(f'<text x="220" y="{y}" {f} font-size="14" font-weight="600" fill="#F7F3E8" text-anchor="end">{escape(str(v))}</text>')
if total:
    for i, (lang, n) in enumerate(langs.most_common(4)):
        y = 55 + i * 30
        p = n / total
        s.append(f'<text x="275" y="{y+10}" {f} font-size="12" fill="#F7F3E8">{escape(lang)}</text>')
        s.append(f'<text x="465" y="{y+10}" {f} font-size="12" fill="#F7F3E8" fill-opacity="0.8" text-anchor="end">{p*100:.0f}%</text>')
        s.append(f'<rect x="275" y="{y+16}" width="190" height="6" rx="3" fill="#2B3B66"/>')
        s.append(f'<rect x="275" y="{y+16}" width="{190*p:.0f}" height="6" rx="3" fill="#F2A33A"/>')
else:
    s.append(f'<text x="275" y="75" {f} font-size="13" fill="#F7F3E8" fill-opacity="0.7">No data yet</text>')
s.append("</svg>")
open("stats.svg", "w", encoding="utf-8").write("\n".join(s))
print("updated; repos listed:", len(lines))
