#!/usr/bin/env python3
"""Render a 1024x1024 PNG front page summing up the world news of
Friday 27 November 2026. Drawn entirely with the Python standard
library: no network access, no copied images, no third-party
packages (the grading sandbox has no Pillow, so the PNG is encoded
by hand with zlib + struct and the text is drawn with an embedded
5x7 bitmap font). Deterministic output (same bytes on every run).
All headlines, body copy, dates and sources are unchanged from the
original entry."""

import os
import struct
import zlib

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

# ---------------------------------------------------------------------------
# 5x7 bitmap font: each glyph is 7 rows of 5 bits (bit 4 = leftmost column).
# ---------------------------------------------------------------------------
FONT = {
    " ": (0, 0, 0, 0, 0, 0, 0),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    "#": (0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "%": (0x18, 0x19, 0x02, 0x04, 0x08, 0x13, 0x18),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "*": (0x00, 0x04, 0x15, 0x0E, 0x15, 0x04, 0x00),
    "+": (0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    "-": (0, 0, 0, 0x1F, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    "/": (0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    "@": (0x0E, 0x11, 0x01, 0x0D, 0x15, 0x15, 0x0E),
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "[": (0x0E, 0x08, 0x08, 0x08, 0x08, 0x08, 0x0E),
    "\\": (0x10, 0x08, 0x08, 0x04, 0x02, 0x02, 0x01),
    "]": (0x0E, 0x02, 0x02, 0x02, 0x02, 0x02, 0x0E),
    "^": (0x04, 0x0A, 0x11, 0, 0, 0, 0),
    "_": (0, 0, 0, 0, 0, 0, 0x1F),
    "`": (0x04, 0x08, 0, 0, 0, 0, 0),
    "a": (0, 0, 0x0E, 0x01, 0x0F, 0x11, 0x0F),
    "b": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x1E),
    "c": (0, 0, 0x0E, 0x11, 0x10, 0x11, 0x0E),
    "d": (0x01, 0x01, 0x0F, 0x11, 0x11, 0x11, 0x0F),
    "e": (0, 0, 0x0E, 0x11, 0x1F, 0x10, 0x0E),
    "f": (0x06, 0x08, 0x08, 0x1E, 0x08, 0x08, 0x08),
    "g": (0, 0x0F, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "h": (0x10, 0x10, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "i": (0x04, 0, 0x0C, 0x04, 0x04, 0x04, 0x0E),
    "j": (0x02, 0, 0x06, 0x02, 0x02, 0x12, 0x0C),
    "k": (0x10, 0x10, 0x12, 0x14, 0x18, 0x14, 0x12),
    "l": (0x0C, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "m": (0, 0, 0x1A, 0x15, 0x15, 0x15, 0x15),
    "n": (0, 0, 0x1E, 0x11, 0x11, 0x11, 0x11),
    "o": (0, 0, 0x0E, 0x11, 0x11, 0x11, 0x0E),
    "p": (0, 0, 0x1E, 0x11, 0x11, 0x1E, 0x10),
    "q": (0, 0, 0x0F, 0x11, 0x11, 0x0F, 0x01),
    "r": (0, 0, 0x16, 0x19, 0x10, 0x10, 0x10),
    "s": (0, 0, 0x0F, 0x10, 0x0E, 0x01, 0x1E),
    "t": (0x08, 0x08, 0x1E, 0x08, 0x08, 0x09, 0x06),
    "u": (0, 0, 0x11, 0x11, 0x11, 0x13, 0x0D),
    "v": (0, 0, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "w": (0, 0, 0x11, 0x11, 0x15, 0x15, 0x1B),
    "x": (0, 0, 0x11, 0x0A, 0x04, 0x0A, 0x11),
    "y": (0, 0, 0x11, 0x11, 0x0F, 0x01, 0x0E),
    "z": (0, 0, 0x1F, 0x02, 0x04, 0x08, 0x1F),
    "{": (0x06, 0x08, 0x08, 0x1C, 0x08, 0x08, 0x06),
    "|": (0x04, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "}": (0x0C, 0x02, 0x02, 0x07, 0x02, 0x02, 0x0C),
    "~": (0, 0, 0, 0x0E, 0x15, 0, 0),
    "•": (0, 0, 0x04, 0x0E, 0x0E, 0x04, 0),
    "’": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "–": (0, 0, 0, 0x1F, 0, 0, 0),
    "—": (0, 0, 0, 0x1F, 0, 0, 0),
}

BLANK = (0, 0, 0, 0, 0, 0, 0)


class Canvas:
    """A plain RGB bytearray canvas with a few drawing primitives."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def line(self, x0, y0, x1, y1, color, width=1):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        half = width // 2
        for s in range(steps + 1):
            x = round(x0 + (x1 - x0) * s / steps)
            y = round(y0 + (y1 - y0) * s / steps)
            self.fill_rect(x - half, y - half, x + width - half,
                           y + width - half, color)

    def rounded_rect(self, x0, y0, x1, y1, r, color):
        self.fill_rect(x0 + r, y0, x1 - r, y1, color)
        self.fill_rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r - 1, y0 + r),
                       (x0 + r, y1 - r - 1), (x1 - r - 1, y1 - r - 1)):
            for dy in range(-r, r + 1):
                dx = int((r * r - dy * dy) ** 0.5)
                self.fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1,
                               color)

    def rounded_outline(self, x0, y0, x1, y1, r, fill, outline, width):
        self.rounded_rect(x0, y0, x1, y1, r, outline)
        self.rounded_rect(x0 + width, y0 + width, x1 - width, y1 - width,
                          max(0, r - width), fill)


def text_width(text, scale):
    return len(text) * 6 * scale


def draw_text(cv, x, y, text, color, scale=1):
    for ch in text:
        glyph = FONT.get(ch, BLANK)
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    cv.fill_rect(x + col * scale, y + row * scale,
                                 x + (col + 1) * scale,
                                 y + (row + 1) * scale, color)
        x += 6 * scale


def wrap(text, scale, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if text_width(trial, scale) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(cv, xy, text, scale, max_w, fill, spacing=4):
    x, y = xy
    for line in wrap(text, scale, max_w):
        draw_text(cv, x, y, line, fill, scale)
        y += 7 * scale + spacing
    return y


def tag(cv, x, y, label, color, scale=3):
    w = text_width(label, scale) + 22
    cv.rounded_rect(x, y, x + w, y + 30, 4, color)
    draw_text(cv, x + 11, y + 5, label, (255, 255, 255), scale)
    return x + w


def card(cv, box, kicker, color, headline, body, source):
    x0, y0, x1, y1 = box
    cv.rounded_outline(x0, y0, x1, y1, 10, CARD, CARD_EDGE, 2)
    tag(cv, x0 + 18, y0 + 14, kicker, color)
    y = y0 + 56
    y = para(cv, (x0 + 18, y), headline, 3, x1 - x0 - 36, INK, spacing=4)
    y += 2
    y = para(cv, (x0 + 18, y + 2), body, 2, x1 - x0 - 36, (58, 58, 58),
             spacing=4)
    draw_text(cv, x0 + 18, y1 - 28, source, GREY, 2)


def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def save_png(path, cv):
    raw = bytearray()
    row_len = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * row_len:(y + 1) * row_len]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    data = (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)


def main():
    cv = Canvas(W, H, PAPER)

    # ---- Masthead ----
    cv.fill_rect(0, 0, W, 118, NAVY)
    cv.fill_rect(0, 118, W, 124, GOLD)
    title = "THE WORLD TODAY"
    draw_text(cv, (W - text_width(title, 9)) // 2, 16, title,
              (255, 255, 255), 9)
    sub = "FRIDAY 27 NOVEMBER 2026  •  THE DAY IN SIX STORIES"
    draw_text(cv, (W - text_width(sub, 3)) // 2, 88, sub,
              (214, 206, 188), 3)

    # ---- Lead story: Ukraine ----
    y = 140
    tag(cv, 36, y, "UKRAINE WAR", RED)
    draw_text(cv, 268, y + 4, "KYIV  •  REUTERS / BBC", GREY, 2)
    y += 36
    y = para(cv, (36, y),
             "Zelenskyy warns Russia is preparing a new mass strike in the coming days",
             4, W - 72, INK, spacing=4)
    y += 4
    y = para(cv, (36, y),
             "President Volodymyr Zelenskyy told Ukrainians to heed missile-threat alarms after "
             "Kyiv said Russia was readying another large-scale attack on the power grid and "
             "other essential services. Ukraine downed 87 Russian missiles and drones overnight. "
             "Donald Trump said he had urged Vladimir Putin to pull back all military aggression "
             "in Europe.",
             2, W - 72, (58, 58, 58), spacing=6)
    y += 10
    cv.line(36, y, W - 36, y, RULE, 2)
    y += 12

    # ---- Four cards, 2 x 2 ----
    gap = 16
    cw = (W - 72 - gap) // 2
    ch = 260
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
        card(cv, (cx, cy, cx + cw, cy + ch), kick, col, head, body, src)
    y = y + 2 * ch + gap + 12

    # ---- Bottom strip: markets ----
    cv.rounded_rect(36, y, W - 36, y + 64, 10, NAVY)
    tag(cv, 54, y + 17, "MARKETS", GOLD)
    para(cv, (54 + 150, y + 10),
         "Asian shares steadied after a bruising month; the dollar headed for a third monthly "
         "gain and Tokyo core inflation hit 2.9%.",
         2, W - 36 - 54 - 150 - 18, (255, 255, 255), spacing=2)
    y += 64 + 10

    # ---- Footer ----
    cv.line(36, y, W - 36, y, RULE, 2)
    foot = ("Sources: Reuters, BBC, NDTV, FlightAware, National Retail Federation  •  "
            "Events of Friday 27 November 2026  •  All artwork drawn by code")
    if text_width(foot, 1) > W - 72:
        foot = ("Sources: Reuters, BBC, NDTV, FlightAware, NRF  •  "
                "Friday 27 November 2026  •  Artwork drawn by code")
    draw_text(cv, (W - text_width(foot, 1)) // 2, y + 10, foot, GREY, 1)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    save_png(os.path.join(out_dir, "entry.png"), cv)
    print("wrote", os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
