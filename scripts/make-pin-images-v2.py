#!/usr/bin/env python3
"""主要記事のピン画像「2デザイン目」（1000x1500 PNG）を作る。投稿用素材で、記事には表示しない。

使い方（リポジトリのルートで実行）:
    python3 scripts/make-pin-images-v2.py            # PINS にある全記事
    python3 scripts/make-pin-images-v2.py <スラッグ>...  # 指定した記事だけ

- 画像は public/images/pins/<スラッグ>-v2.png に保存する。frontmatter は変更しない。
- 1デザイン目（make-pin-images.py: 濃い背景・中央揃え・上下の帯）とは別の絵にする:
  明るい背景、上部の大きな色面に左揃えの見出し、チェックリスト3点、下部の太い帯。
- 文言は記事に書いてある内容だけ。価格は変わるので画像に入れない。結果を約束する文言も使わない。
- 見出しと項目の最終行が1語だけになる文言はエラーで止める。
- 3サイトで同じファイルを使う（サイトはリポジトリ名から選ぶ）。
必要なもの: Pillow、DejaVu フォント（/usr/share/fonts/truetype/dejavu/）。
"""
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
ARTICLES = ROOT / "src" / "content" / "articles"
OUT = ROOT / "public" / "images" / "pins"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
W, H = 1000, 1500
MARGIN = 80
PANEL_H = 700
BAND_TOP = 1290

SITES = {
    "dog-training-tips": {
        "name": "PAWS & PROGRESS",
        "paper": (255, 249, 238),
        "panel": (0, 105, 100),
        "accent": (255, 138, 101),
        # スラッグ: (小見出し, 見出し, 項目3つ, 下部の帯の文言)
        "pins": {
            "brain-training-for-dogs-review": (
                "ONLINE COURSE REVIEW",
                "Is Brain Training for Dogs Worth It?",
                ["What's inside the 7 levels", "Where the course falls short", "Who should skip it"],
                "Read the full review",
            ),
            "brain-training-for-dogs-alternatives": (
                "DOG TRAINING OPTIONS",
                "Online Course, Class, or Private Trainer?",
                ["When free videos are enough", "When a group class fits better", "When to call a professional"],
                "Compare your options",
            ),
        },
    },
    "woodworking-projects-guide": {
        "name": "SAWDUST & PLANS",
        "paper": (247, 244, 233),
        "panel": (38, 84, 66),
        "accent": (214, 106, 52),
        "pins": {
            "tedswoodworking-review": (
                "WOODWORKING PLANS REVIEW",
                "TedsWoodworking: Buy It or Skip It?",
                ["What's in the plan library", "Sales claims we couldn't verify", "Who it suits, and who it doesn't"],
                "Read the full review",
            ),
            "my-shed-plans-review": (
                "SHED PLANS REVIEW",
                "We Read the Free 30-Page Shed Plan",
                ["What the 8x12 sample gets right", "Where text and drawings disagree", "Who should skip My Shed Plans"],
                "See what we found",
            ),
        },
    },
    "relationship-advice-guide": {
        "name": "RELATIONSHIP COMPASS",
        "paper": (253, 245, 240),
        "panel": (36, 76, 104),
        "accent": (226, 112, 92),
        "pins": {
            "his-secret-obsession-review": (
                "HIS SECRET OBSESSION REVIEW",
                "The \"Hero Instinct\": Sound Idea or Hype?",
                ["What the program covers", "Which sales claims to ignore", "Who should skip it"],
                "Read the full review",
            ),
            "his-secret-obsession-vs-relationship-rewrite": (
                "TWO PROGRAMS COMPARED",
                "Still Together, or Drifting Apart?",
                [
                    "His Secret Obsession: dating or together",
                    "Relationship Rewrite: gone cold or just ended",
                    "When to choose neither",
                ],
                "See which one fits",
            ),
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


def make_pin(cfg, kicker, headline, points, cta, dest):
    img = Image.new("RGB", (W, H), cfg["paper"])
    d = ImageDraw.Draw(img)
    textw = W - 2 * MARGIN

    # 上部の色面: 小見出しと見出し（左揃え）
    d.rectangle([0, 0, W, PANEL_H], fill=cfg["panel"])
    d.rectangle([0, PANEL_H, W, PANEL_H + 14], fill=cfg["accent"])
    kick_font, _, ks = fit(d, kicker, BOLD, textw - 50, 1, 36, 28)
    d.rectangle([MARGIN, 92, MARGIN + textw, 92 + ks + 40], fill=cfg["accent"])
    d.text((MARGIN + 25, 92 + (ks + 40) / 2), kicker, font=kick_font, fill=TEXT_DARK, anchor="lm")
    head_font, head_lines, hs = fit(d, headline, BOLD, textw, 4, 100, 64)
    line_h = int(hs * 1.2)
    top = 92 + ks + 40
    y = top + (PANEL_H - top - line_h * len(head_lines)) // 2
    for line in head_lines:
        d.text((MARGIN, y), line, font=head_font, fill=WHITE)
        y += line_h

    # チェックリスト3点（同じ文字サイズにそろえる）
    rows = [fit(d, p, BOLD, textw - 100, 2, 44, 34) for p in points]
    size = min(r[2] for r in rows)
    font = ImageFont.truetype(BOLD, size)
    area_top, area_bottom = PANEL_H + 14, BAND_TOP
    row_h = (area_bottom - area_top - 60) / len(points)
    for i, p in enumerate(points):
        lines = wrap(d, p, font, textw - 100)
        if len(lines) > 1 and len(lines[-1].split()) < 2:
            sys.exit(f"one-word last line: {p!r}")
        cy = area_top + 30 + row_h * (i + 0.5)
        d.ellipse([MARGIN, cy - 34, MARGIN + 68, cy + 34], fill=cfg["panel"])
        d.line([(MARGIN + 18, cy + 1), (MARGIN + 30, cy + 14), (MARGIN + 51, cy - 13)], fill=WHITE, width=8, joint="curve")
        lh = size * 1.25
        ly = cy - lh * (len(lines) - 1) / 2
        for line in lines:
            d.text((MARGIN + 100, ly), line, font=font, fill=TEXT_DARK, anchor="lm")
            ly += lh

    # 下部の太い帯: 誘導の文言とサイト名
    d.rectangle([0, BAND_TOP, W, H], fill=cfg["accent"])
    cta_font, _, _ = fit(d, cta, BOLD, textw, 1, 52, 36)
    d.text((MARGIN, BAND_TOP + 78), cta, font=cta_font, fill=TEXT_DARK, anchor="lm")
    d.text((MARGIN, BAND_TOP + 148), cfg["name"], font=ImageFont.truetype(BOLD, 30), fill=TEXT_DARK, anchor="lm")

    dest.parent.mkdir(parents=True, exist_ok=True)
    img.save(dest, optimize=True)


def main(slugs):
    cfg = site_config()
    pins = cfg["pins"]
    for slug in slugs or pins:
        if slug not in pins:
            sys.exit(f"no pin text for {slug}; add it to PINS")
        if not (ARTICLES / f"{slug}.md").exists():
            sys.exit(f"article not found: {slug}")
        dest = OUT / f"{slug}-v2.png"
        make_pin(cfg, *pins[slug], dest)
        print(dest.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
