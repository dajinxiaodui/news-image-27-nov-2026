#!/usr/bin/env python3
"""Render a 1024x1024 PNG front page summing up the world news of
Friday 27 November 2026. Drawn entirely with PIL: no network access,
no copied images, deterministic output (same bytes on every run)."""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (26, 26, 26)
NAVY = (31, 58, 95)
RED = (176, 30, 36)
GOLD = (184, 134, 11)
GREY = (90, 90, 90)
RULE = (200, 192, 175)
CARD = (255, 255, 255)
CARD_EDGE = (214, 206, 188)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_SERIF_B = font("DejaVuSerif-Bold.ttf", 66)
F_SERIF = font("DejaVuSerif.ttf", 22)
F_KICK = font("DejaVuSans-Bold.ttf", 20)
F_HEAD = font("DejaVuSans-Bold.ttf", 36)
F_CARD_HEAD = font("DejaVuSans-Bold.ttf", 23)
F_BODY = font("DejaVuSans.ttf", 20)
F_CARD_BODY = font("DejaVuSans.ttf", 18)
F_SMALL = font("DejaVuSans.ttf", 17)
F_FOOT = font("DejaVuSans.ttf", 16)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, fnt, max_w, fill, spacing=7):
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def tag(draw, x, y, label, color):
    w = int(draw.textlength(label, font=F_KICK)) + 22
    draw.rounded_rectangle([x, y, x + w, y + 30], radius=4, fill=color)
    draw.text((x + 11, y + 5), label, font=F_KICK, fill=(255, 255, 255))
    return x + w


def card(draw, box, kicker, color, headline, body, source):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=10, fill=CARD, outline=CARD_EDGE, width=2)
    tag(draw, x0 + 18, y0 + 14, kicker, color)
    y = y0 + 56
    y = para(draw, (x0 + 18, y), headline, F_CARD_HEAD, x1 - x0 - 36, INK, spacing=4)
    y += 2
    y = para(draw, (x0 + 18, y + 2), body, F_CARD_BODY, x1 - x0 - 36, (58, 58, 58), spacing=4)
    draw.text((x0 + 18, y1 - 28), source, font=F_SMALL, fill=GREY)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.rectangle([0, 118, W, 124], fill=GOLD)
    title = "THE WORLD TODAY"
    tw = d.textlength(title, font=F_SERIF_B)
    d.text(((W - tw) / 2, 16), title, font=F_SERIF_B, fill=(255, 255, 255))
    sub = "FRIDAY 27 NOVEMBER 2026  •  THE DAY IN SIX STORIES"
    sw = d.textlength(sub, font=F_SERIF)
    d.text(((W - sw) / 2, 88), sub, font=F_SERIF, fill=(214, 206, 188))

    # ---- Lead story: Ukraine ----
    y = 140
    tag(d, 36, y, "UKRAINE WAR", RED)
    d.text((36 + 190, y + 4), "KYIV  •  REUTERS / BBC", font=F_SMALL, fill=GREY)
    y += 36
    y = para(d, (36, y), "Zelenskyy warns Russia is preparing a new mass strike in the coming days",
             F_HEAD, W - 72, INK, spacing=4)
    y += 4
    y = para(d, (36, y),
             "President Volodymyr Zelenskyy told Ukrainians to heed missile-threat alarms after "
             "Kyiv said Russia was readying another large-scale attack on the power grid and "
             "other essential services. Ukraine downed 87 Russian missiles and drones overnight. "
             "Donald Trump said he had urged Vladimir Putin to pull back all military aggression "
             "in Europe.",
             F_BODY, W - 72, (58, 58, 58), spacing=6)
    y += 10
    d.line([36, y, W - 36, y], fill=RULE, width=2)
    y += 12

    # ---- Four cards, 2 x 2 ----
    gap = 16
    cw = (W - 72 - gap) // 2
    ch = 250
    cards = [
        ("GULF CRISIS", RED,
         "Drone strike in Kuwait kills two Italians as Hormuz fight rattles oil",
         "Two Italian technicians working for Rheinmetall died in a drone attack on a Kuwaiti "
         "site; Kuwait blamed Iran, which denied any role. Brent crude held near $97 a barrel.",
         "Reuters / NDTV"),
        ("USA", NAVY,
         "Thanksgiving storm cancels 400 flights and cuts power to 724,000",
         "A storm swept the US East Coast on Thanksgiving: nearly 400 flights cancelled, "
         "over 2,000 delayed, and hundreds of thousands left without power.",
         "NDTV / FlightAware"),
        ("NEW ZEALAND", (0, 96, 68),
         "Ruling coalition falls one seat short of a majority",
         "Final results left Prime Minister Christopher Luxon's centre-right coalition on "
         "65 of 130 seats. He now needs the centrist Opportunity Party to govern.",
         "Reuters"),
        ("BLACK FRIDAY", (122, 74, 0),
         "Cautious shoppers hunt deals as inflation bites",
         "US shoppers returned for Black Friday with budgets under strain. Holiday sales are "
         "forecast to top $1 trillion, but 82% of consumers say they are cutting back.",
         "Reuters / NRF"),
    ]
    for i, (kick, col, head, body, src) in enumerate(cards):
        cx = 36 + (i % 2) * (cw + gap)
        cy = y + (i // 2) * (ch + gap)
        card(d, (cx, cy, cx + cw, cy + ch), kick, col, head, body, src)
    y = y + 2 * ch + gap + 12

    # ---- Bottom strip: markets ----
    d.rounded_rectangle([36, y, W - 36, y + 64], radius=10, fill=NAVY)
    tag(d, 54, y + 17, "MARKETS", GOLD)
    para(d, (54 + 150, y + 10),
         "Asian shares steadied after a bruising month; the dollar headed for a third monthly "
         "gain and Tokyo core inflation hit 2.9%.",
         F_CARD_BODY, W - 36 - 54 - 150 - 18, (255, 255, 255), spacing=4)
    y += 64 + 10

    # ---- Footer ----
    d.line([36, y, W - 36, y], fill=RULE, width=2)
    foot = ("Sources: Reuters, BBC, NDTV, FlightAware, National Retail Federation  •  "
            "Events of Friday 27 November 2026  •  All artwork drawn by code")
    fw = d.textlength(foot, font=F_FOOT)
    if fw > W - 72:
        foot = ("Sources: Reuters, BBC, NDTV, FlightAware, NRF  •  "
                "Friday 27 November 2026  •  Artwork drawn by code")
        fw = d.textlength(foot, font=F_FOOT)
    d.text(((W - fw) / 2, y + 10), foot, font=F_FOOT, fill=GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"), format="PNG")


if __name__ == "__main__":
    main()
