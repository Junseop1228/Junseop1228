"""Check every link in README.md and data/profile.yml. Prints a Markdown report.

Exit code is 0 even when links are broken, so the monthly review issue always gets created.
"""
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILES = [ROOT / "README.md", ROOT / "data" / "profile.yml"]
URL_RE = re.compile(r"https?://[^\s)\"'<>]+")
REL_RE = re.compile(r'(?:src|srcset|href)="((?!https?:|mailto:|#)[^"]+)"|\]\(((?!https?:|mailto:|#)[^)]+)\)')


def check_url(url):
    for method in ("HEAD", "GET"):
        try:
            req = urllib.request.Request(url, method=method, headers={"User-Agent": "profile-link-check"})
            with urllib.request.urlopen(req, timeout=20) as r:
                if r.status < 400:
                    return None
        except Exception as e:
            err = str(e)
    return err


def main():
    urls, rels = set(), set()
    for f in FILES:
        text = f.read_text(encoding="utf-8")
        urls |= set(u.rstrip(".,") for u in URL_RE.findall(text))
        for a, b in REL_RE.findall(text):
            rels.add(a or b)
    broken = []
    for u in sorted(urls):
        err = check_url(u)
        if err:
            broken.append(f"- {u} — {err}")
    for r in sorted(rels):
        if not (ROOT / r.split("#")[0]).exists():
            broken.append(f"- `{r}` — file not found in this repo")
    print(f"Checked {len(urls)} URLs and {len(rels)} local paths.\n")
    print("\n".join(broken) if broken else "No broken links found.")


if __name__ == "__main__":
    main()
