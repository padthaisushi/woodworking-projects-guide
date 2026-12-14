#!/usr/bin/env python3
"""My Shed Plans の無料サンプル（8x12 小屋、30ページPDF）から、レビュー冒頭のオファーボックス用の画像を切り出す。

捏造しない方針のため、画像はすべて実物のサンプルPDFのページから切り出す（加工は切り抜き・縮小・ラベルのみ）。
  - 9ページ目: BUILDING SECTION（断面図）
  - 4ページ目: MATERIALS & CUTTING LISTS（材料リストの冒頭）

使い方:
  curl -sSL -o /tmp/sample/sample.pdf https://www.myshedplans.com/newar/12BY8shedplan.pdf
  python3 scripts/make-sample-figure.py /tmp/sample/sample.pdf
出力: public/images/figures/my-shed-plans-sample.jpg
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

DPI = 165  # 座標は 110dpi で測ったので 1.5 倍する
K = DPI / 110

# (ページ, 110dpi での切り抜き範囲 left, top, right, bottom, ラベル)
CROPS = [
    (9, (140, 430, 770, 1112), "Building section (p. 9)"),
    (4, (100, 55, 835, 590), "Materials & cutting list (p. 4)"),
]

OUT_H = 620  # 各パネルの高さ（px）
GAP = 24
PAD = 20
LABEL_H = 46


def font(size: int, bold: bool = True):
    for p in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def render(pdf: Path, page: int, tmp: Path) -> Image.Image:
    prefix = tmp / f"p{page}"
    subprocess.run(["pdftoppm", "-r", str(DPI), "-png", "-f", str(page), "-l", str(page), str(pdf), str(prefix)], check=True)
    return Image.open(next(tmp.glob(f"p{page}-*.png"))).convert("RGB")


def main() -> None:
    pdf = Path(sys.argv[1]).resolve()
    out = Path(__file__).resolve().parent.parent / "public/images/figures/my-shed-plans-sample.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    panels = []
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        for page, box, label in CROPS:
            im = render(pdf, page, tmp).crop(tuple(int(v * K) for v in box))
            im = im.resize((int(im.width * OUT_H / im.height), OUT_H), Image.LANCZOS)
            panels.append((im, label))
    W = PAD * 2 + sum(p.width for p, _ in panels) + GAP * (len(panels) - 1)
    H = PAD * 2 + OUT_H + LABEL_H
    canvas = Image.new("RGB", (W, H), "#f7f2e9")
    d = ImageDraw.Draw(canvas)
    x = PAD
    f = font(24)
    for im, label in panels:
        canvas.paste(im, (x, PAD))
        d.rectangle([x - 1, PAD - 1, x + im.width, PAD + OUT_H], outline="#e3d8c4", width=2)
        d.text((x, PAD + OUT_H + 12), label, fill="#2c2013", font=f)
        x += im.width + GAP
    canvas.save(out, "JPEG", quality=82, optimize=True, progressive=True)
    print(out, canvas.size, out.stat().st_size)


if __name__ == "__main__":
    main()
