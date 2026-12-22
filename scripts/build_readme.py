"""Build README.md and header chips from data/profile.yml.

Usage: python scripts/build_readme.py
Runs locally or in the "Build README" GitHub Action. Needs PyYAML.
If the GitHub API call fails, the previous "Recent activity" block is kept.
"""
import json
import os
import re
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "profile.yml"
README = ROOT / "README.md"
CHIPS = ROOT / "assets" / "chips"
USER = "Junseop1228"

# ---------- chips ----------
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
THEMES = {
    "light": {"label_bg": "#eaeef2", "label_fg": "#57606a", "value_bg": "#ffffff", "value_fg": "#1f2328", "border": "#d0d7de"},
    "dark": {"label_bg": "#21262d", "label_fg": "#8b949e", "value_bg": "#0d1117", "value_fg": "#e6edf3", "border": "#30363d"},
}
# Approximate Helvetica advance widths (em) for width estimation.
NARROW = set("iIl.,:;'|!·")
SEMI = set("frtj()[] -/")
WIDE = set("mwMW@%")


def text_width(s, size, bold=False):
    w = 0.0
    for ch in s:
        if ch in NARROW:
            w += 0.28
        elif ch in SEMI:
            w += 0.36
        elif ch in WIDE:
            w += 0.86
        elif ch.isupper() or ch.isdigit() or ch == "×":
            w += 0.66 if ch.isupper() else 0.56
        else:
            w += 0.54
    return w * size * (1.06 if bold else 1.0) * 1.12  # margin for wider system fonts


def chip_svg(label, value, theme):
    t = THEMES[theme]
    h, size, pad, r = 28, 12, 11, 6
    lw = round(text_width(label, size) + 2 * pad)
    vw = round(text_width(value, size, bold=True) + 2 * pad)
    w = lw + vw
    esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}: {esc(value)}">
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{r}" fill="{t['value_bg']}"/>
  <path d="M{r + 0.5},0.5 H{lw} V{h - 0.5} H{r + 0.5} A{r - 0.5},{r - 0.5} 0 0 1 0.5,{h - r - 0.5} V{r + 0.5} A{r - 0.5},{r - 0.5} 0 0 1 {r + 0.5},0.5 Z" fill="{t['label_bg']}"/>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="{r}" fill="none" stroke="{t['border']}"/>
  <g font-family="{FONT}" font-size="{size}" dominant-baseline="central">
    <text x="{pad}" y="{h / 2}" fill="{t['label_fg']}">{esc(label)}</text>
    <text x="{lw + pad}" y="{h / 2}" fill="{t['value_fg']}" font-weight="600">{esc(value)}</text>
  </g>
</svg>
"""


def build_chips(chips):
    CHIPS.mkdir(parents=True, exist_ok=True)
    html = []
    for c in chips:
        if c.get("enabled", True) is False:
            continue
        for theme in THEMES:
            (CHIPS / f"{c['id']}-{theme}.svg").write_text(chip_svg(c["label"], str(c["value"]), theme), encoding="utf-8", newline="\n")
        alt = f"{c['label']}: {c['value']}"
        pic = (
            f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/chips/{c["id"]}-dark.svg">'
            f'<img alt="{alt}" src="assets/chips/{c["id"]}-light.svg" height="28"></picture>'
        )
        html.append(f'<a href="{c["href"]}">{pic}</a>' if c.get("href") else pic)
    return "\n".join(html)


# ---------- recent activity ----------
START, END = "<!-- recent_activity starts -->", "<!-- recent_activity ends -->"


def recent_activity(limit):
    url = f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=50"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", f"Bearer {os.environ['GITHUB_TOKEN']}")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            repos = json.load(resp)
    except Exception as e:  # keep the previous block on failure
        print("recent activity: API failed, keeping previous block:", e)
        old = README.read_text(encoding="utf-8") if README.exists() else ""
        m = re.search(re.escape(START) + r"\n(.*?)\n" + re.escape(END), old, re.S)
        return m.group(1) if m else ""
    picked = [r for r in repos if not r["fork"] and not r["private"] and r["name"] != USER][:limit]
    return "\n\n".join(f"**[{r['name']}]({r['html_url']})**<br><sub>pushed {r['pushed_at'][:10]}</sub>" for r in picked)


# ---------- README ----------
def item_md(it):
    name = f"**[{it['name']}]({it['url']})**" if it.get("url") else f"**{it['name']}**"
    if it.get("private"):
        name += " <sub>`private`</sub>"
    return f"{name}<br><sub>{it['note']}</sub>"


def column_md(col):
    head = f"### {col['title']}\n\n"
    if col.get("auto") == "recent_activity":
        return head + f"{START}\n{recent_activity(col.get('limit', 5))}\n{END}\n"
    return head + "\n\n".join(item_md(it) for it in col["items"]) + "\n"


def build():
    d = yaml.safe_load(DATA.read_text(encoding="utf-8"))
    width = f"{100 // len(d['columns'])}%"
    cells = "".join(f'<td valign="top" width="{width}">\n\n{column_md(c)}\n</td>' for c in d["columns"])
    about = "\n\n".join(" ".join(p.split()) for p in d["about"])
    c = d["contact"]
    readme = f"""<!-- Generated from data/profile.yml by scripts/build_readme.py — edit the YAML, not this file. -->
# {d['name']}

> **{d['tagline']}**

{build_chips(d['chips'])}

{about}

<table><tr>{cells}</tr></table>

---

**Now** · {d['now']}

<sub>{c['email']} · {c['location']} · This page is generated from [data/profile.yml](data/profile.yml); recent activity updates daily.</sub>
"""
    README.write_text(readme, encoding="utf-8", newline="\n")
    print("README.md written")


if __name__ == "__main__":
    build()
