"""Draw 1280x640 social preview cards from data/profile.yml (social_cards).

Output: assets/social/<repo>.png — upload each one in the repo's Settings > Social preview.
Runs in the "Build README" action (Ubuntu with fonts-inter). Locally it falls back to any font found.
"""
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "social"
FONT_DIRS = [Path("/usr/share/fonts/opentype/inter"), Path("/usr/share/fonts/truetype/inter"), Path("C:/Windows/Fonts")]
FALLBACK = {"InterDisplay-Bold.otf": "segoeuib.ttf", "InterDisplay-Medium.otf": "segoeui.ttf",
            "Inter-Medium.otf": "segoeui.ttf", "Inter-SemiBold.otf": "seguisb.ttf"}

PAPER, GRID, GRID2 = (245, 247, 248), (227, 232, 235), (212, 219, 224)
INK, INK2, ACCENT = (20, 32, 43), (91, 107, 120), (232, 89, 12)
W, H = 1280, 640


def font(name, size):
    for d in FONT_DIRS:
        for n in (name, FALLBACK.get(name, "")):
            if n and (d / n).exists():
                return ImageFont.truetype(str(d / n), size)
    return ImageFont.load_default()


def fit(draw, text, name, size, maxw):
    while size > 12:
        f = font(name, size)
        if draw.textlength(text, font=f) <= maxw:
            return f
        size -= 4
    return font(name, size)


def wrap(draw, text, f, maxw):
    lines = [""]
    for w in text.split():
        t = (lines[-1] + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw:
            lines[-1] = t
        else:
            lines.append(w)
    return lines


def card(c, owner, name):
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 20):
        d.line([(x, 0), (x, H)], fill=GRID2 if x % 100 == 0 else GRID)
    for y in range(0, H, 20):
        d.line([(0, y), (W, y)], fill=GRID2 if y % 100 == 0 else GRID)
    left = 80
    d.text((left, 70), c["context"], font=font("Inter-Medium.otf", 24), fill=INK2)
    d.text((left, 108), c["title"], font=fit(d, c["title"], "InterDisplay-Medium.otf", 54, 1120), fill=INK)
    d.text((left, 190), c["metric"], font=fit(d, c["metric"], "InterDisplay-Bold.otf", 190, 1120), fill=ACCENT)
    cf, y = font("Inter-Medium.otf", 26), 430
    for line in wrap(d, c["caption"], cf, 700):
        d.text((left, y), line, font=cf, fill=INK2)
        y += 36
    # Title block, as on an engineering drawing
    rows = [("Role", c["role"]), ("Year", str(c["year"])), ("Repo", c["repo"])]
    bx0, by0, bx1, rh = 820, 470, 1200, 36
    by1 = by0 + rh * len(rows)
    d.rectangle([bx0, by0, bx1, by1], fill=PAPER, outline=INK, width=2)
    d.line([(bx0 + 90, by0), (bx0 + 90, by1)], fill=INK)
    for i, (k, v) in enumerate(rows):
        yy = by0 + i * rh
        if i:
            d.line([(bx0, yy), (bx1, yy)], fill=INK)
        d.text((bx0 + 14, yy + 9), k, font=font("Inter-Medium.otf", 17), fill=INK2)
        d.text((bx0 + 104, yy + 8), v, font=fit(d, v, "Inter-SemiBold.otf", 18, bx1 - bx0 - 114), fill=INK)
    nf = font("Inter-SemiBold.otf", 18)
    d.text((bx0, by1 + 14), name, font=nf, fill=INK)
    d.text((bx0 + d.textlength(name, font=nf) + 14, by1 + 14), f"github.com/{owner}", font=font("Inter-Medium.otf", 18), fill=INK2)
    return im


def main():
    data = yaml.safe_load((ROOT / "data" / "profile.yml").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    for c in data.get("social_cards", []):
        card(c, "Junseop1228", data["name"]).save(OUT / f"{c['repo']}.png", optimize=True)
        print("card:", c["repo"])


if __name__ == "__main__":
    main()
