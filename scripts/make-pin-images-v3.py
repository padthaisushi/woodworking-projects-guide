#!/usr/bin/env python3
"""主要記事のピン画像「3デザイン目」＝写真ベース（1000x1500 PNG）を作る。投稿用素材で、記事には表示しない。

使い方（リポジトリのルートで実行）:
    python3 scripts/make-pin-images-v3.py --photos-dir <写真フォルダ>     # PINS にある全記事（<スラッグ>.jpg を読む）
    python3 scripts/make-pin-images-v3.py --photo <スラッグ>=<写真パス>   # 指定した記事だけ（複数指定可）

- 画像は public/images/pins/<スラッグ>-v3.png に保存する。frontmatter は変更しない。
- 1・2デザイン目との違い: 上部55%が写真、下部の色面に左揃えの見出しとチェック項目2点まで、最下部に細めの帯。
- 元写真は repo に入れない。入手元・写真家・URL は public/images/pins/SOURCES-v3.md に記録する。
  写真を差し替えたら、下の credit と SOURCES-v3.md も必ず直す。
- 文言は記事に書いてある内容だけ。価格は画像に入れない。結果を約束する文言も使わない。
- 見出しと項目の最終行が1語だけになる文言はエラーで止める。
- 3サイトで同じファイルを使う（サイトはリポジトリ名から選ぶ）。
必要なもの: Pillow、DejaVu フォント（/usr/share/fonts/truetype/dejavu/）。
"""
import argparse
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
ARTICLES = ROOT / "src" / "content" / "articles"
OUT = ROOT / "public" / "images" / "pins"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
W, H = 1000, 1500
MARGIN = 70
PHOTO_H = 830
RULE_H = 12
BAND_TOP = 1350

# focus: 切り抜きの中心（0〜1、横・縦）。zoom: 1 で最大範囲、大きくすると寄る。
# max_lines: 見出しの最大行数（省略時 3）。句の途中で改行されるときに減らす。
SITES = {
    "dog-training-tips": {
        "name": "PAWS & PROGRESS",
        "panel": (0, 105, 100),
        "accent": (255, 138, 101),
        "pins": {
            "brain-training-for-dogs-review": {
                "headline": "Is Brain Training for Dogs Worth It?",
                "points": ["What's inside the 7 levels", "Who should skip it"],
                "cta": "Read the full review",
                "credit": "Photo: Dogfluence.com / Unsplash",
                "focus": (0.5, 0.37),
            },
            "brain-training-for-dogs-alternatives": {
                "headline": "Online Course, Class, or Private Trainer?",
                "points": ["When free videos are enough", "When to call a professional"],
                "cta": "Compare your options",
                "credit": "Photo: Zach Lucero / Unsplash",
                "focus": (0.55, 0.5),
            },
        },
    },
    "woodworking-projects-guide": {
        "name": "SAWDUST & PLANS",
        "panel": (38, 84, 66),
        "accent": (214, 106, 52),
        "pins": {
            "tedswoodworking-review": {
                "headline": "TedsWoodworking: Buy It or Skip It?",
                "points": ["What's in the plan library", "Claims we couldn't verify"],
                "cta": "Read the full review",
                "credit": "Photo: Minh Đức / Unsplash",
                "focus": (0.9, 0.5),
            },
            "my-shed-plans-review": {
                "headline": "We Read the Free 30-Page Shed Plan",
                "points": ["What the sample gets right", "Where text and drawings differ"],
                "cta": "See what we found",
                "credit": "Photo: Ries Bosch / Unsplash",
                "focus": (0.536, 0.5),
            },
        },
    },
    "relationship-advice-guide": {
        "name": "RELATIONSHIP COMPASS",
        "panel": (36, 76, 104),
        "accent": (226, 112, 92),
        "pins": {
            "his-secret-obsession-review": {
                "headline": "The \"Hero Instinct\": Sound Idea or Hype?",
                "points": ["What the program covers", "Who should skip it"],
                "cta": "Read the full review",
                "credit": "Photo: Leslie Jones / Unsplash",
                "focus": (0.53, 0.5),
                "max_lines": 2,
            },
            "his-secret-obsession-vs-relationship-rewrite": {
                "headline": "Still Together, or Drifting Apart?",
                "points": ["Two programs, side by side", "When to choose neither"],
                "cta": "See which one fits",
                "credit": "Photo: Tung Hoang / Unsplash",
                "focus": (0.55, 0.5),
            },
        },
    },
}

WHITE = (255, 255, 255)
TEXT_DARK = (34, 34, 34)


def site_config():
    for key, cfg in SITES.items():
        if key in ROOT.name:
            return cfg
    sys.exit(f"unknown site for repo folder: {ROOT.name}")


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


def fit(draw, text, path, maxw, max_lines, start, stop):
    # 行数と幅に収まり、最終行が1語だけにならない最大サイズを選ぶ
    for size in range(start, stop - 1, -2):
        font = ImageFont.truetype(path, size)
        lines = wrap(draw, text, font, maxw)
        if (
            len(lines) <= max_lines
            and all(draw.textlength(l, font=font) <= maxw for l in lines)
            and (len(lines) == 1 or len(lines[-1].split()) > 1)
        ):
            return font, lines, size
    sys.exit(f"text does not fit (or leaves a one-word last line): {text!r}")


def crop_photo(path, focus, zoom):
    photo = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    pw, ph = photo.size
    scale = min(pw / W, ph / PHOTO_H) / zoom
    if scale < 1:
        sys.exit(f"photo is too small for the crop: {path} {photo.size}")
    cw, ch = W * scale, PHOTO_H * scale
    x = min(max(pw * focus[0] - cw / 2, 0), pw - cw)
    y = min(max(ph * focus[1] - ch / 2, 0), ph - ch)
    return photo.resize((W, PHOTO_H), Image.LANCZOS, box=(x, y, x + cw, y + ch))


def make_pin(cfg, pin, photo, dest):
    if len(pin["points"]) > 2:
        sys.exit(f"use at most 2 points: {pin['points']}")
    img = Image.new("RGB", (W, H), cfg["panel"])
    img.paste(crop_photo(photo, pin["focus"], pin.get("zoom", 1)), (0, 0))

    # 写真の下端だけ暗くして、撮影者名を読めるようにする
    fade = 90
    mask = Image.new("L", (1, fade))
    mask.putdata([int(170 * i / (fade - 1)) for i in range(fade)])
    img.paste((0, 0, 0), (0, PHOTO_H - fade), mask.resize((W, fade)))

    d = ImageDraw.Draw(img)
    textw = W - 2 * MARGIN
    d.text((W - 24, PHOTO_H - 24), pin["credit"], font=ImageFont.truetype(REG, 20), fill=WHITE, anchor="rm")
    d.rectangle([0, PHOTO_H, W, PHOTO_H + RULE_H - 1], fill=cfg["accent"])

    # 下部の色面: 見出しとチェック項目を、上下の余白が等しくなるように置く
    _, head_lines, hs = fit(d, pin["headline"], BOLD, textw, pin.get("max_lines", 3), 92, 64)
    head_font = ImageFont.truetype(BOLD, hs)
    head_lh = int(hs * 1.16)
    size = min(fit(d, p, BOLD, textw - 62, 1, 40, 32)[2] for p in pin["points"])
    point_font = ImageFont.truetype(BOLD, size)
    point_lh, gap = 58, 24
    block = head_lh * len(head_lines) + gap + point_lh * len(pin["points"])
    area_top = PHOTO_H + RULE_H
    if block > BAND_TOP - area_top - 40:
        sys.exit(f"panel text is too tall: {pin['headline']!r}")
    y = area_top + (BAND_TOP - area_top - block) / 2
    for line in head_lines:
        d.text((MARGIN, y + head_lh / 2), line, font=head_font, fill=WHITE, anchor="lm")
        y += head_lh
    y += gap
    for p in pin["points"]:
        cy = y + point_lh / 2
        d.line([(MARGIN + 4, cy + 1), (MARGIN + 16, cy + 14), (MARGIN + 40, cy - 14)], fill=cfg["accent"], width=9, joint="curve")
        d.text((MARGIN + 62, cy), p, font=point_font, fill=WHITE, anchor="lm")
        y += point_lh

    # 最下部の帯: 誘導の文言とサイト名
    d.rectangle([0, BAND_TOP, W, H], fill=cfg["accent"])
    cta_font, _, _ = fit(d, pin["cta"], BOLD, textw, 1, 48, 36)
    d.text((MARGIN, BAND_TOP + 54), pin["cta"], font=cta_font, fill=TEXT_DARK, anchor="lm")
    d.text((MARGIN, BAND_TOP + 110), cfg["name"], font=ImageFont.truetype(BOLD, 28), fill=TEXT_DARK, anchor="lm")

    dest.parent.mkdir(parents=True, exist_ok=True)
    img.save(dest, optimize=True)


def main():
    ap = argparse.ArgumentParser(description="写真ベースのピン画像（3デザイン目）を作る")
    ap.add_argument("--photos-dir", type=pathlib.Path, help="<スラッグ>.jpg が入ったフォルダ")
    ap.add_argument("--photo", action="append", default=[], metavar="SLUG=PATH")
    args = ap.parse_args()
    cfg = site_config()
    pins = cfg["pins"]
    photos = {s: args.photos_dir / f"{s}.jpg" for s in pins} if args.photos_dir else {}
    for item in args.photo:
        slug, sep, path = item.partition("=")
        if not sep:
            ap.error(f"--photo needs SLUG=PATH: {item}")
        photos[slug] = pathlib.Path(path)
    if not photos:
        ap.error("give --photos-dir or --photo")
    for slug, photo in photos.items():
        if slug not in pins:
            sys.exit(f"no pin text for {slug}; add it to SITES")
        if not (ARTICLES / f"{slug}.md").exists():
            sys.exit(f"article not found: {slug}")
        if not photo.is_file():
            sys.exit(f"photo not found: {photo}")
        dest = OUT / f"{slug}-v3.png"
        make_pin(cfg, pins[slug], photo, dest)
        print(dest.relative_to(ROOT))


if __name__ == "__main__":
    main()
