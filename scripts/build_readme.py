"""Refresh the 'Recent activity' block in README.md with recently pushed public repos."""
import json
import os
import re
import urllib.request

USER = "Junseop1228"
LIMIT = 5
README = os.path.join(os.path.dirname(__file__), "..", "README.md")


def fetch_repos():
    url = f"https://api.github.com/users/{USER}/repos?sort=pushed&per_page=50"
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def build_block(repos):
    picked = [r for r in repos if not r["fork"] and not r["private"] and r["name"] != USER][:LIMIT]
    lines = []
    for r in picked:
        desc = (r["description"] or "").strip()
        desc = f" — {desc}" if desc else ""
        lines.append(f"- [{r['name']}]({r['html_url']}){desc} · <sub>updated {r['pushed_at'][:10]}</sub>")
    return "\n".join(lines)


def main():
    with open(README, encoding="utf-8") as f:
        content = f.read()
    block = build_block(fetch_repos())
    pattern = re.compile(r"<!-- recent_activity starts -->.*?<!-- recent_activity ends -->", re.DOTALL)
    new = pattern.sub(f"<!-- recent_activity starts -->\n{block}\n<!-- recent_activity ends -->", content)
    with open(README, "w", encoding="utf-8", newline="\n") as f:
        f.write(new)


if __name__ == "__main__":
    main()
