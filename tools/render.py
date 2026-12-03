#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news front page (1024x1024 PNG).

Deterministic: Pillow only, no network, no clock, no randomness.
Layout is a broadsheet front page:
  * masthead + black date band naming Thursday 3 December 2026
  * full-width lead: Russian strikes on Kyiv and across Ukraine
  * five more stories in a two-column grid (Buffett, Epstein files,
    Rubio/NATO warning, Kim-Xi in Beijing, Nvidia hearing)
  * an "In brief" strip with four short items
  * footer naming the edition
Run: python3 tools/render.py  (writes assets/entry.png)
"""

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PAGE = 1024
MARGIN = 28
RIGHT = PAGE - MARGIN
W = RIGHT - MARGIN

PAPER = (250, 247, 238)
INK = (18, 18, 18)
GREY = (96, 90, 78)
RED = (172, 32, 28)
NAVY = (24, 64, 110)
GOLD = (176, 132, 32)
RULE = (70, 66, 58)
CARD = (255, 253, 247)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SERIF_BOLD = FONT_DIR / "DejaVuSerif-Bold.ttf"
SERIF = FONT_DIR / "DejaVuSerif.ttf"
SERIF_ITALIC = FONT_DIR / "DejaVuSerif-Italic.ttf"
SANS_BOLD = FONT_DIR / "DejaVuSans-Bold.ttf"
SANS = FONT_DIR / "DejaVuSans.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(str(path), size)
    except Exception:
        return ImageFont.load_default()


def wrap_text(draw, text, fnt, max_width):
    out = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split():
            trial = (cur + " " + word).strip()
            if draw.textlength(trial, font=fnt) <= max_width or not cur:
                cur = trial
            else:
                out.append(cur)
                cur = word
        if cur:
            out.append(cur)
    return out


def draw_wrapped(draw, x, y, text, fnt, max_width, leading, fill=INK):
    for line in wrap_text(draw, text, fnt, max_width):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def hline(draw, x, y, width, weight=2, fill=RULE):
    draw.rectangle([x, y, x + width - 1, y + weight - 1], fill=fill)
    return y + weight


def draw_globe(draw, cx, cy, r):
    """Simple line globe emblem for the lead block."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=3)
    draw.ellipse([cx - r // 2, cy - r, cx + r // 2, cy + r], outline=NAVY, width=2)
    draw.line([cx - r, cy, cx + r, cy], fill=NAVY, width=2)
    draw.arc([cx - r, cy - r // 2, cx + r, cy + r // 2], 0, 180, fill=NAVY, width=2)
    draw.arc([cx - r, cy - r // 2, cx + r, cy + r // 2], 180, 360, fill=NAVY, width=2)


def draw_card(draw, box, kicker, headline, body, accent, head_size=21):
    x, y, w, h = box
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=CARD, outline=INK, width=2)
    draw.rectangle([x, y, x + w - 1, y + 6], fill=accent)
    pad = 15
    ix = x + pad
    iw = w - 2 * pad
    cur = y + 16
    draw.text((ix, cur), kicker.upper(), font=font(SANS_BOLD, 13), fill=accent)
    cur += 22
    cur = draw_wrapped(draw, ix, cur, headline, font(SERIF_BOLD, head_size),
                       iw, head_size + 5)
    cur += 5
    hline(draw, ix, cur, iw, weight=1)
    cur += 9
    draw_wrapped(draw, ix, cur, body, font(SERIF, 15), iw, 19)


def build():
    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    y = 26
    d.text((MARGIN, y), "THE WORLD IN ONE DAY",
           font=font(SERIF_BOLD, 52), fill=INK)
    y += 66
    d.text((MARGIN, y), "The day's world news, in a single picture",
           font=font(SERIF_ITALIC, 19), fill=GREY)
    y += 30
    hline(d, MARGIN, y, W, weight=3)
    y += 6
    # Date band
    d.rectangle([MARGIN, y, RIGHT - 1, y + 44], fill=INK)
    d.text((MARGIN + 14, y + 9), "THURSDAY  3  DECEMBER  2026",
           font=font(SANS_BOLD, 22), fill=(255, 255, 255))
    d.text((RIGHT - 14 - d.textlength("KYIV  •  WASHINGTON  •  BEIJING",
           font=font(SANS_BOLD, 13)), y + 15), "KYIV  •  WASHINGTON  •  BEIJING",
           font=font(SANS_BOLD, 13), fill=(200, 200, 200))
    y += 44 + 8
    hline(d, MARGIN, y, W, weight=3)
    y += 12

    # ---- Lead story ----
    lead_top = y
    lead_h = 188
    d.rectangle([MARGIN, lead_top, RIGHT - 1, lead_top + lead_h - 1],
                fill=(255, 255, 255), outline=INK, width=2)
    d.rectangle([MARGIN, lead_top, RIGHT - 1, lead_top + 7], fill=RED)
    lx = MARGIN + 16
    lw = W - 32 - 120  # leave room for the globe emblem
    cur = lead_top + 18
    d.text((lx, cur), "UKRAINE  •  LEAD STORY", font=font(SANS_BOLD, 14), fill=RED)
    cur += 24
    cur = draw_wrapped(d, lx, cur, "Kyiv under fire: strikes kill at least 25",
                       font(SERIF_BOLD, 34), lw, 40)
    cur += 4
    draw_wrapped(d, lx, cur,
                 "Russian drones and missiles hit Kyiv, Kharkiv and other "
                 "cities; a drone blast damages the German embassy in Kyiv "
                 "and a bus station in Kharkiv. NATO ministers meet in "
                 "Brussels as the war's toll grows.",
                 font(SERIF, 16), lw, 21)
    draw_globe(d, RIGHT - 72, lead_top + 108, 46)
    d.text((RIGHT - 118, lead_top + lead_h - 26), "3 DEC 2026",
           font=font(SANS_BOLD, 12), fill=NAVY)
    y = lead_top + lead_h + 14

    # ---- Grid: five stories, two columns ----
    col_w = (W - 14) // 2
    row_h = 142
    gap = 14
    stories = [
        ("UNITED STATES", "Buffett dies at 96",
         "Investor Warren Buffett, the Berkshire Hathaway chief "
         "known as the Oracle of Omaha, dies aged 96.",
         NAVY, 21),
        ("UNITED STATES", "Senate passes Epstein files bill",
         "The US Senate unanimously passes a bill forcing the "
         "release of more Jeffrey Epstein files.",
         RED, 21),
        ("NATO  •  BRUSSELS", "Rubio: war could spread",
         "US Secretary of State Marco Rubio warns NATO ministers "
         "the Ukraine war risks spreading beyond its borders.",
         NAVY, 21),
        ("CHINA", "Kim meets Xi in Beijing",
         "North Korea's Kim Jong Un, on his first state visit to "
         "China, holds talks with Xi Jinping; the two pledge "
         "closer ties.",
         RED, 21),
        ("TECHNOLOGY", "Nvidia chief faces Congress",
         "Nvidia CEO Jensen Huang is questioned by US lawmakers "
         "over advanced AI chips reaching China.",
         NAVY, 21),
    ]
    positions = [
        (MARGIN, y),
        (MARGIN + col_w + gap, y),
        (MARGIN, y + row_h + gap),
        (MARGIN + col_w + gap, y + row_h + gap),
        (MARGIN, y + 2 * (row_h + gap)),
    ]
    for (kicker, head, body, accent, hs), (sx, sy) in zip(stories, positions):
        draw_card(d, (sx, sy, col_w, row_h), kicker, head, body, accent, hs)
    # Sixth cell: markets box
    mx, my = MARGIN + col_w + gap, y + 2 * (row_h + gap)
    d.rectangle([mx, my, mx + col_w - 1, my + row_h - 1],
                fill=INK, outline=INK, width=2)
    cur = my + 16
    d.text((mx + 15, cur), "MARKETS  •  3 DECEMBER", font=font(SANS_BOLD, 13),
           fill=(232, 196, 90))
    cur += 26
    for line in ["Dollar and yields climb as rate",
                 "expectations rise; Brent crude",
                 "holds near $92 on Hormuz worries.",
                 "Nikkei +1.7%  •  FTSE +1.3%"]:
        d.text((mx + 15, cur), line, font=font(SERIF, 16), fill=(245, 245, 245))
        cur += 22
    y = y + 3 * row_h + 2 * gap + 14

    # ---- In brief ----
    d.text((MARGIN, y), "IN BRIEF", font=font(SANS_BOLD, 15), fill=RED)
    y += 24
    hline(d, MARGIN, y, W, weight=2)
    y += 10
    briefs = [
        "Pope Leo XIV condemns settler attacks on two churches in the West Bank.",
        "Heavy rain floods tents of displaced families in Gaza.",
        "Global temperatures passed 2\u00b0C above pre-industrial levels in November \u2014 a first.",
        "Houthi missile debris injures four people in Riyadh.",
    ]
    for item in briefs:
        d.text((MARGIN, y), "\u25aa", font=font(SANS_BOLD, 14), fill=RED)
        y = draw_wrapped(d, MARGIN + 22, y, item, font(SERIF, 15), W - 22, 19)
        y += 2
    y += 6
    hline(d, MARGIN, y, W, weight=2)
    y += 10
    d.text((MARGIN, y), "3 December 2026 \u2014 the day's world news in one image  •  drawn with Pillow, no network",
           font=font(SANS, 13), fill=GREY)
    return img


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=None)
    args = parser.parse_args()
    here = Path(__file__).resolve().parent.parent
    out = Path(args.out) if args.out else here / "assets" / "entry.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    build().save(out, format="PNG", optimize=True)
    print("wrote %s (%d bytes)" % (out, out.stat().st_size))


if __name__ == "__main__":
    main()
