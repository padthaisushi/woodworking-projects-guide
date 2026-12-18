#!/usr/bin/env python3
"""Pinterest 用の縦長ピン画像（1000x1500 PNG）を作る。記事には表示しない（投稿用素材）。

使い方（リポジトリのルートで実行）:
    python3 scripts/make-pin-images.py            # PINS にある全記事
    python3 scripts/make-pin-images.py <スラッグ>...  # 指定した記事だけ

- 画像は public/images/pins/<スラッグ>.png に保存する。frontmatter は変更しない。
- デザインは既存のピン画像（public/images/pin_*.png）に合わせている:
  上下の帯、右上と左下の円弧、サイト名、短い線、大きな見出し、補足文、下部のボタン風ラベル。
- サイト名・配色はリポジトリ名から自動で選ぶ。各記事の文言は下の PINS に書く
  （誇大表現は使わず、記事に書いてある内容だけを書く）。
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

SITES = {
    "dog-training-tips": {
        "name": "PAWS & PROGRESS",
        "bg": (27, 38, 74),
        "accent": (255, 193, 7),
        # (見出し, 補足文, ボタンの文言)
        "pins": {
            "stop-dog-guarding-couch-or-bed": (
                "Dog Guarding the Couch or Bed?",
                "A calm, no-confrontation plan to reduce space guarding",
                "5-step safe plan",
            ),
            "teach-place-command": (
                "Teach Your Dog 'Place'",
                "\"Go to your bed\" step by step - from mat to doorbell",
                "Step-by-step method",
            ),
            "calm-a-hyperactive-dog": (
                "How to Calm a Hyperactive Dog",
                "Exercise, brain games, and trained calm - not just more walks",
                "5-step plan + indoor ideas",
            ),
            "stop-nuisance-barking-at-window": (
                "Dog Barks at the Window?",
                "A management + training plan for passersby and the mail carrier",
                "Step-by-step plan",
            ),
            "stop-dog-chasing-cars-or-bikes": (
                "Dog Chases Cars or Bikes?",
                "A safety-first training plan for chasing joggers, bikes, and cars",
                "Safety first + step-by-step",
            ),
            "marker-words-vs-clickers": (
                "Marker Words vs. Clickers",
                "Which one should you use? The practical differences explained",
                "How to decide",
            ),
            "crate-train-adult-dog": (
                "Crate Train an Adult Dog",
                "Not just for puppies - a patient method for adult and rescue dogs",
                "Step-by-step + timeline",
            ),
            "stop-dog-howling-when-alone": (
                "Dog Howls When You're Gone?",
                "Why it happens, how it differs from separation anxiety, and what helps",
                "Step-by-step plan",
            ),
        },
    },
    "woodworking-projects-guide": {
        "name": "SAWDUST & PLANS",
        "bg": (74, 48, 32),
        "accent": (255, 183, 77),
        "pins": {
            "my-shed-plans-review": (
                "My Shed Plans: Honest Review",
                "What the free 8x12 sample plan shows - and the sales page claims to doubt",
                "Score, price & pros/cons",
            ),
            "shed-foundation-types": (
                "Gravel, Blocks, or Skids?",
                "How to choose a shed foundation that stays level and dry",
                "Compare 3 shed bases",
            ),
            "how-to-finish-wood": (
                "Stain, Paint, or Polyurethane?",
                "How to choose a wood finish - plus finishing in a cold garage",
                "Cold-weather finishing tips",
            ),
            "shed-roof-styles": (
                "Gable, Lean-To, or Gambrel?",
                "Shed roof styles compared for rain, snow, storage, and difficulty",
                "Side-by-side comparison",
            ),
            "what-size-shed-do-i-need": (
                "What Size Shed Do You Need?",
                "Measure your stuff, test the footprint, then choose",
                "5 steps before you build",
            ),
            "shed-kit-vs-building-from-plans": (
                "Shed Kit or Build From Plans?",
                "Compare cost, time, tools and how much you can change",
                "Which route fits you?",
            ),
            "wall-key-holder-from-scrap-wood": (
                "DIY Wall Key Holder",
                "One scrap 1x4, five hooks, and how to hang it securely",
                "Hand tools, one afternoon",
            ),
            "how-to-build-a-shed": (
                "How to Build Your First Shed",
                "Permits, foundation, floor, walls and roof, in the order you build",
                "Beginner step-by-step",
            ),
            "tedswoodworking-vs-my-shed-plans": (
                "TedsWoodworking or My Shed Plans?",
                "Range, price, shed plans and refund terms compared",
                "Which plan library fits you?",
            ),
            "my-shed-plans-alternatives": (
                "My Shed Plans vs Free Plans and Kits",
                "Plus single plans, a general library and hiring a builder",
                "Which shed route fits you?",
            ),
            "choose-the-right-wood-glue": (
                "Which Wood Glue to Use?",
                "PVA vs polyurethane vs epoxy - and why glue fails in a cold garage",
                "Indoor, outdoor + winter tips",
            ),
            "cedar-fence-picket-planter-box": (
                "Cedar Fence Picket Planter Box",
                "3 pickets + one 2x2 - no table saw, no angled cuts",
                "Full cut list + step-by-step",
            ),
            "screw-into-wood-without-splitting": (
                "Screw Into Wood Without Splitting",
                "Pilot hole sizes for #6, #8 and #10 screws + stripped hole fix",
                "Pilot hole chart inside",
            ),
            "build-a-wooden-storage-bench": (
                "DIY Wooden Storage Bench",
                "Hinged lid, strong corners, and a lid support that protects hands",
                "Step-by-step build",
            ),
            "build-a-simple-bookshelf": (
                "Build a Simple Bookshelf",
                "Dados vs pocket holes - and how to keep shelves from sagging",
                "Beginner step-by-step",
            ),
            "build-a-birdhouse-from-scratch": (
                "How to Build a Birdhouse",
                "Entrance hole size, drainage, and ventilation done right",
                "Beginner step-by-step",
            ),
            "best-wood-for-beginners": (
                "Best Wood for Beginners",
                "Pine vs poplar vs cedar vs basswood - which to buy first",
                "Indoor, outdoor, paint or stain",
            ),
        },
    },
}

TEXT_DARK = (34, 34, 34)
WHITE = (255, 255, 255)
SUB = (230, 230, 230)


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
    # 行数の上限に収まり、どの単語もはみ出さない最大サイズを選ぶ
    for size in range(start, stop - 1, -2):
        font = ImageFont.truetype(path, size)
        lines = wrap(draw, text, font, maxw)
        if len(lines) <= max_lines and all(draw.textlength(l, font=font) <= maxw for l in lines):
            return font, lines, size
    return font, lines, size


def centered(draw, y, lines, font, line_h, fill):
    for line in lines:
        x = (W - draw.textlength(line, font=font)) / 2
        draw.text((x, y), line, font=font, fill=fill)
        y += line_h
    return y


def make_pin(cfg, headline, sub, cta, dest):
    bg, accent = cfg["bg"], cfg["accent"]
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)

    # 飾り（既存ピンと同じ位置）
    d.ellipse([990 - 248, 70 - 248, 990 + 248, 70 + 248], outline=accent, width=5)
    d.ellipse([30 - 248, 1230 - 248, 30 + 248, 1230 + 248], outline=accent, width=5)
    d.rectangle([0, 0, W, 24], fill=accent)
    d.rectangle([0, H - 25, W, H], fill=accent)

    name_font = ImageFont.truetype(BOLD, 38)
    nx = (W - d.textlength(cfg["name"], font=name_font)) / 2
    d.text((nx, 152), cfg["name"], font=name_font, fill=accent)
    d.rectangle([410, 277, 590, 284], fill=accent)

    # 見出し（大きく、最大4行）と補足文（最大3行）
    head_font, head_lines, hs = fit(d, headline, BOLD, 840, 4, 96, 64)
    sub_font, sub_lines, ss = fit(d, sub, REG, 800, 3, 48, 36)
    head_h = int(hs * 1.22)
    sub_h = int(ss * 1.4)
    block = head_h * len(head_lines) + 50 + sub_h * len(sub_lines)
    top, bottom = 360, 1120
    y = top + max(0, (bottom - top - block) // 2 - 40)
    y = centered(d, y, head_lines, head_font, head_h, WHITE)
    centered(d, y + 50, sub_lines, sub_font, sub_h, SUB)

    # ボタン風ラベル
    cta_font, _, _ = fit(d, cta, BOLD, 760, 1, 46, 32)
    tw = d.textlength(cta, font=cta_font)
    bw = tw + 90
    x0 = (W - bw) / 2
    d.rounded_rectangle([x0, 1170, x0 + bw, 1290], radius=60, fill=accent)
    tb = d.textbbox((0, 0), cta, font=cta_font)
    ty = 1230 - (tb[1] + tb[3]) / 2
    d.text(((W - tw) / 2, ty), cta, font=cta_font, fill=TEXT_DARK)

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
        dest = OUT / f"{slug}.png"
        make_pin(cfg, *pins[slug], dest)
        print(dest.relative_to(ROOT))


if __name__ == "__main__":
    main(sys.argv[1:])
