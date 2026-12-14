#!/usr/bin/env python3
"""記事タイトル入りのシンプルな OGP 画像（1200x630 PNG）を作り、記事の frontmatter に image を設定する。

使い方（リポジトリのルートで実行）:
    python3 scripts/make-og-images.py <記事スラッグ> [<記事スラッグ> ...]

- 画像は public/images/og/<スラッグ>.png に保存する。
- frontmatter に image: "images/og/<スラッグ>.png" を追加する（すでに image があれば変更しない）。
- サイト名・配色・URL はリポジトリ名から自動で選ぶ。
必要なもの: Pillow、DejaVu フォント（/usr/share/fonts/truetype/dejavu/）。
"""
import pathlib
import re
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
ARTICLES = ROOT / "src" / "content" / "articles"
OUT = ROOT / "public" / "images" / "og"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
W, H = 1200, 630

SITES = {
    "dog-training-tips": {
        "name": "PAWS & PROGRESS",
        "url": "padthaisushi.github.io/dog-training-tips",
        "bg": (43, 35, 32),
        "accent": (226, 128, 70),
    },
    "woodworking-projects-guide": {
        "name": "SAWDUST & PLANS",
        "url": "padthaisushi.github.io/woodworking-projects-guide",
        "bg": (44, 32, 19),
        "accent": (214, 160, 96),
    },
}


def site_config():
    for key, cfg in SITES.items():
        if key in ROOT.name:
            return cfg
    sys.exit(f"unknown site for repo folder: {ROOT.name}")


def frontmatter_value(text, key):
    m = re.search(rf'^{key}:\s*"(.*)"\s*$', text, re.M)
    return m.group(1).replace('\\"', '"') if m else None


def wrap(draw, text, font, maxw):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= maxw:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_title(draw, title, maxw, maxh):
    # 4行以内・枠内に収まる最大の文字サイズを選ぶ
    for size in range(72, 34, -2):
        font = ImageFont.truetype(BOLD, size)
        lines = wrap(draw, title, font, maxw)
        line_h = int(size * 1.22)
        if len(lines) <= 4 and line_h * len(lines) <= maxh:
            return font, lines, line_h
    return font, lines[:4], line_h


def make_image(cfg, title, category, dest):
    img = Image.new("RGB", (W, H), cfg["bg"])
    d = ImageDraw.Draw(img)
    accent = cfg["accent"]
    pad = 80
    d.rectangle([0, 0, 16, H], fill=accent)
    d.ellipse([W - 230, -150, W + 150, 230], outline=accent, width=5)

    d.text((pad, 62), cfg["name"], font=ImageFont.truetype(BOLD, 30), fill=accent)
    if category:
        d.text((pad, 108), category.upper(), font=ImageFont.truetype(REG, 24), fill=(205, 195, 185))

    top, bottom = 170, H - 120
    font, lines, line_h = fit_title(d, title, W - pad * 2 - 80, bottom - top)
    y = top + (bottom - top - line_h * len(lines)) // 2
    for line in lines:
        d.text((pad, y), line, font=font, fill=(255, 255, 255))
        y += line_h

    d.line([(pad, H - 92), (pad + 120, H - 92)], fill=accent, width=6)
    d.text((pad, H - 72), cfg["url"], font=ImageFont.truetype(REG, 26), fill=(205, 195, 185))
    dest.parent.mkdir(parents=True, exist_ok=True)
    img.save(dest, optimize=True)


def set_image(md_path, rel):
    text = md_path.read_text()
    if re.search(r"^image:", text, re.M):
        return False
    text = re.sub(r"^(category:.*)$", rf'\1\nimage: "{rel}"', text, count=1, flags=re.M)
    md_path.write_text(text)
    return True


def main(slugs):
    cfg = site_config()
    for slug in slugs:
        md = ARTICLES / f"{slug}.md"
        text = md.read_text()
        title = frontmatter_value(text, "title")
        category = frontmatter_value(text, "category")
        dest = OUT / f"{slug}.png"
        make_image(cfg, title, category, dest)
        changed = set_image(md, f"images/og/{slug}.png")
        print(f"{dest.relative_to(ROOT)}  frontmatter {'updated' if changed else 'unchanged'}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
