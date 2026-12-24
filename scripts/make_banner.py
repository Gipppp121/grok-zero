"""Render assets/banner.png (1280x480) in strict black and white."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H = 1280, 480
BLACK, INK, LINE, GREY, LIGHT, WHITE = "#000000", "#0a0a0a", "#262626", "#737373", "#a3a3a3", "#ffffff"
F = "/usr/share/fonts/truetype/sand-box/google/"


def font(name, size, weight=None):
    f = ImageFont.truetype(F + name, size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def main():
    im = Image.new("RGB", (W, H), BLACK)
    d = ImageDraw.Draw(im)
    # hairline grid
    for x in range(0, W + 1, 40):
        d.line([(x, 0), (x, H)], fill="#111111")
    for y in range(0, H + 1, 40):
        d.line([(0, y), (W, y)], fill="#111111")
    m = 28
    d.rectangle([m, m, W - m, H - m], outline="#3a3a3a", width=1)
    # corner ticks
    for cx, cy in ((m, m), (W - m, m), (m, H - m), (W - m, H - m)):
        d.line([(cx - 8, cy), (cx + 8, cy)], fill=WHITE)
        d.line([(cx, cy - 8), (cx, cy + 8)], fill=WHITE)

    mono = font("Geist Mono/GeistMono-VariableFont_wght.ttf", 15, 500)
    mono_s = font("Geist Mono/GeistMono-VariableFont_wght.ttf", 13, 400)
    big = font("Inter/Inter-VariableFont_opsz,wght.ttf", 132, 800)

    # top meta row
    d.line([(m, 76), (W - m, 76)], fill="#3a3a3a")
    d.text((m + 22, 44), "GROK-ZERO  /  OPEN SOURCE  /  MIT", font=mono, fill=LIGHT)
    right = "5 SEATS   4 LANES   PROOF GATES"
    d.text((W - m - 22 - d.textlength(right, font=mono), 44), right, font=mono, fill=LIGHT)

    # wordmark
    d.text((m + 22, 118), "GROK", font=big, fill=WHITE)
    d.text((m + 22, 250), "ZERO", font=big, fill=WHITE)
    # outline ZERO alt: draw ZERO with stroke only? keep solid.

    d.text((m + 24, 404), "MONOCHROME MULTI-AGENT GRID FOR GROK BOT", font=mono, fill=GREY)

    # logo block on the right
    logo = Image.open(ROOT / "assets/grok-bot-logo.png").convert("RGBA")
    size = 236
    logo = logo.resize((size, size), Image.LANCZOS)
    lx, ly = 880, 122
    # pixel dissolve: sample logo to blocks for a terminal feel on the left edge
    im.paste(logo, (lx, ly), logo)

    # vertical divider
    d.line([(820, 76), (820, H - m)], fill="#3a3a3a")
    d.line([(m, 392), (820, 392)], fill="#3a3a3a")

    # seat strip under logo
    seats = ["LEAD", "SCOUT", "MAKER", "JUDGE", "CLERK"]
    sx = 836
    for s in seats:
        tw = d.textlength(s, font=mono_s)
        d.text((sx, 404), s, font=mono_s, fill=LIGHT)
        sx += tw + 22

    im.save(ROOT / "assets/banner.png", optimize=True)
    print("wrote", ROOT / "assets/banner.png", im.size)


if __name__ == "__main__":
    main()
