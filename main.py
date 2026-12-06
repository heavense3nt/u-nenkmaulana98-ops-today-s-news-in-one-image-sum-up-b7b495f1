#!/usr/bin/env python3
"""THE WORLD IN ONE DAY -- Sunday 6 December 2026.

A single-page newspaper front page (1024x1024 PNG) summing up the world
news of Sunday 6 December 2026, drawn procedurally with Python 3.13
standard library only (zlib + struct for the PNG encoder, no Pillow,
no network).  All news is embedded in this file; the program is fully
deterministic: same bytes out on every run.

Writes /output/entry.png (max 1024x1024, max 1 MiB).
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------------------
# 5x7 bitmap font (uppercase, lowercase, digits, punctuation).
# Each glyph is 7 rows of 5 characters; '#' is ink, '.' is blank.
# ---------------------------------------------------------------------------
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '@': ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    '[': ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    ']': ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    '<': ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    '>': ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
}

# ---------------------------------------------------------------------------
# Palette (newsprint)
# ---------------------------------------------------------------------------
PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (163, 22, 33)
NAVY = (31, 58, 95)
GREY = (110, 105, 95)
LIGHT = (232, 226, 214)
GOLD = (176, 124, 32)
GREEN = (34, 110, 60)
CARD = (255, 253, 247)


class Canvas:
    """A plain RGB pixel buffer with tiny drawing primitives."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill(x, y, w, t, c)
        self.fill(x, y + h - t, w, t, c)
        self.fill(x, y, t, h, c)
        self.fill(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.fill(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.fill(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 <= d2 <= r * r:
                    self.set(xx, yy, c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        # filled triangle via scanline interpolation
        pts = sorted(((x0, y0), (x1, y1), (x2, y2)), key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts

        def edge(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)

        for y in range(ay, cy + 1):
            if y < by:
                xa = edge(ax, ay, bx, by, y)
                xb = edge(ax, ay, cx, cy, y)
            else:
                xa = edge(bx, by, cx, cy, y)
                xb = edge(ax, ay, cx, cy, y)
            lo, hi = (int(min(xa, xb)), int(max(xa, xb)))
            self.fill(lo, y, hi - lo + 1, 1, c)

    # -- text ---------------------------------------------------------------
    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row[col] == '1':
                        self.fill(cx + col * scale, y + r * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale if s else 0

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, c)

    def wrap(self, text, scale, max_w):
        """Greedy word wrap; returns list of lines that fit max_w."""
        lines, cur = [], ""
        for word in text.split(" "):
            trial = (cur + " " + word).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, text, scale, c, max_w, leading=None):
        lh = leading if leading is not None else 7 * scale + 3
        yy = y
        for ln in self.wrap(text, scale, max_w):
            self.text(x, yy, ln, scale, c)
            yy += lh
        return yy


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        start = y * cv.w * 3
        raw += cv.px[start:start + cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ---------------------------------------------------------------------------
# The news of Sunday 6 December 2026 (as reported by the time of build).
# Every story names its source and the date 6 December 2026 on the page.
# Sources: Crypto.news, CoinDesk, Reuters, US Central Command, US Army,
# Xinhua/state media, BBC, The Guardian, RBI, UNESCO, FIDE, The Hindu.
# ---------------------------------------------------------------------------

LEAD = {
    "kicker": "MARKETS IN TURMOIL",
    "headline": "Bitcoin crashes below $42,000 in a brutal week",
    "body": ("Bitcoin fell to $40,833 on Saturday, its lowest since January "
             "2024, after a Friday-night flash crash wiped out leveraged "
             "bets. Investors realised a record $5 billion in losses on "
             "Friday alone."),
    "source": "Crypto.news / CoinDesk - 6 December 2026",
}

# (section, headline, body, source, icon)
STORIES = [
    ("DEFENCE",
     "US F-16 goes down near the Strait of Hormuz",
     "A US Air Force F-16 crashed near the Strait of Hormuz on Friday and "
     "its pilot was rescued, as Washington watches the US-Iran conflict "
     "for signs it could spiral out of control.",
     "US Central Command / Reuters - 6 Dec 2026", "jet"),
    ("JUSTICE",
     "Fort Hood gunman executed by firing squad",
     "Nidal Hasan, the former Army major who killed 13 people in the 2009 "
     "Fort Hood shooting, was executed by firing squad on Saturday at "
     "Fort Hood, Texas.",
     "US Army / WH News - 6 Dec 2026", "gavel"),
    ("DISASTER",
     "26 killed as truck catches fire in China tunnel",
     "A heavy truck caught fire in the Jikeng tunnel on the "
     "Shenyang-Haikou expressway in Fujian province late on Friday, "
     "killing 26 people, state media reported.",
     "Xinhua / WH News - 6 Dec 2026", "tunnel"),
    ("SECURITY",
     "Militants kill five at Pakistan mine, seize hostages",
     "Five people were killed and 14 wounded in a militant attack on the "
     "Reko Diq mining project in Balochistan, with foreign workers among "
     "those taken hostage.",
     "Reuters / BBC - 6 Dec 2026", "mine"),
    ("ECONOMY",
     "India's central bank lifts rate to 6%",
     "The Reserve Bank of India raised its benchmark repo rate by 50 "
     "basis points to 6% to fight stubborn inflation, a sharper move "
     "than markets had expected.",
     "RBI / Press reports - 6 Dec 2026", "bank"),
    ("WHITE HOUSE",
     "Trump picks Mike Waltz as press secretary",
     "President Donald Trump named UN Ambassador Mike Waltz as his next "
     "White House press secretary, starting 1 January 2027.",
     "AP / The Daily Jagran - 6 Dec 2026", "podium"),
    ("DIPLOMACY",
     "Putin unlikely to attend G20 in Florida",
     "President Trump said Vladimir Putin is not expected at the G20 "
     "summit in Florida on 14-15 December; Russia will be represented "
     "by Foreign Minister Sergey Lavrov.",
     "Reuters - 6 Dec 2026", "globe"),
    ("INTELLIGENCE",
     "MI6 chief warns of AI-boosted Russian lies",
     "Britain's MI6 chief warned of weaponised Russian disinformation "
     "amplified by AI during a key election year, accusing Moscow of "
     "sabotage, assassinations and cyber attacks.",
     "BBC / The Guardian - 6 Dec 2026", "eye"),
    ("CULTURE",
     "Henna joins UNESCO heritage list",
     "UNESCO recognised henna as Intangible Cultural Heritage, taking "
     "India's total to 17 inscriptions on the list.",
     "UNESCO / The Daily Jagran - 6 Dec 2026", "hand"),
    ("SPORT",
     "Gukesh draws eighth game at World Chess title match",
     "World champion D. Gukesh drew the eighth game against Javokhir "
     "Sindarov at the World Chess Championship, keeping the match "
     "finely balanced.",
     "FIDE / The Hindu - 6 Dec 2026", "chess"),
]

# Market strip: BTC price at 03:52 UTC on 6 Dec 2026 (Finnhub/Binance),
# Dec 5 close and low, Nasdaq Friday move, ETF flows, liquidations.
MARKET = [
    ("BITCOIN", "$44,162", "-24.5% in 5 days"),
    ("BTC SAT LOW", "$40,833", "lowest since Jan 2024"),
    ("NASDAQ FRI", "-2.4%", "AI stocks sold off"),
    ("ETF OUTFLOWS", "$1.25bn", "two sessions, BTC funds"),
    ("LIQUIDATIONS", "$3.79bn", "24h, mostly longs"),
]

# BTC daily closes Dec 3-6 for the lead chart (Finnhub/Binance USDT).
CHART = [("3 Dec", 58935), ("4 Dec", 52853), ("5 Dec", 45028),
         ("6 Dec", 44162)]
CHART_LO, CHART_HI = 40000, 60000

# ---------------------------------------------------------------------------
# Small procedural scene icons, drawn in a 64x64 box.
# ---------------------------------------------------------------------------

def icon(cv, x, y, kind, c):
    if kind == "jet":
        cv.tri(x + 6, y + 34, x + 58, y + 30, x + 34, y + 38, c)
        cv.tri(x + 30, y + 20, x + 44, y + 32, x + 34, y + 34, c)
        cv.tri(x + 26, y + 44, x + 40, y + 36, x + 32, y + 46, c)
        cv.fill(x + 52, y + 28, 8, 4, c)
    elif kind == "gavel":
        cv.line(x + 12, y + 52, x + 50, y + 14, c, 5)
        cv.fill(x + 8, y + 8, 22, 12, c)
        cv.fill(x + 6, y + 50, 52, 5, c)
    elif kind == "tunnel":
        cv.fill(x + 6, y + 14, 52, 40, c)
        cv.fill(x + 16, y + 24, 32, 30, PAPER)
        cv.fill(x + 24, y + 34, 16, 20, c)
        cv.tri(x + 26, y + 40, x + 38, y + 40, x + 32, y + 30, GOLD)
    elif kind == "mine":
        cv.tri(x + 6, y + 54, x + 32, y + 12, x + 58, y + 54, c)
        cv.fill(x + 26, y + 40, 12, 14, INK)
        cv.fill(x + 44, y + 18, 14, 4, c)
    elif kind == "bank":
        cv.tri(x + 6, y + 26, x + 32, y + 8, x + 58, y + 26, c)
        cv.fill(x + 10, y + 28, 44, 4, c)
        for i in range(4):
            cv.fill(x + 12 + i * 12, y + 34, 5, 18, c)
        cv.fill(x + 8, y + 54, 48, 4, c)
    elif kind == "podium":
        cv.fill(x + 22, y + 20, 20, 34, c)
        cv.fill(x + 16, y + 14, 32, 6, c)
        cv.circle(x + 32, y + 10, 5, c)
        cv.fill(x + 8, y + 54, 48, 4, c)
    elif kind == "globe":
        cv.circle(x + 32, y + 32, 22, c)
        cv.circle(x + 32, y + 32, 18, PAPER)
        cv.fill(x + 18, y + 22, 12, 8, c)
        cv.fill(x + 36, y + 38, 12, 8, c)
        cv.fill(x + 40, y + 20, 8, 6, c)
    elif kind == "eye":
        cv.tri(x + 8, y + 32, x + 32, y + 14, x + 56, y + 32, c)
        cv.tri(x + 8, y + 32, x + 32, y + 50, x + 56, y + 32, c)
        cv.circle(x + 32, y + 32, 9, PAPER)
        cv.circle(x + 32, y + 32, 5, c)
    elif kind == "hand":
        cv.fill(x + 24, y + 10, 6, 26, c)
        cv.fill(x + 32, y + 8, 6, 28, c)
        cv.fill(x + 40, y + 12, 6, 24, c)
        cv.fill(x + 16, y + 18, 6, 20, c)
        cv.fill(x + 16, y + 36, 34, 16, c)
        cv.circle(x + 33, y + 44, 6, GOLD)
    elif kind == "chess":
        for r in range(4):
            for col in range(4):
                if (r + col) % 2 == 0:
                    cv.fill(x + 8 + col * 12, y + 8 + r * 12, 12, 12, c)
        cv.rect(x + 8, y + 8, 48, 48, c, 2)
        cv.circle(x + 26, y + 26, 8, RED)
        cv.circle(x + 38, y + 38, 8, NAVY)


# ---------------------------------------------------------------------------
# Layout
# ---------------------------------------------------------------------------

def masthead(cv):
    cv.fill(0, 0, W, 118, NAVY)
    cv.text_center(W // 2, 14, "THE WORLD IN ONE DAY", 7, PAPER)
    cv.hline(24, 76, W - 48, GOLD, 3)
    cv.text_center(W // 2, 86, "SUNDAY, 6 DECEMBER 2026  -  ONE PAGE, ONE DAY",
                   2, PAPER)
    cv.text(24, 86, "EDITION 1", 2, GOLD)
    right = "PRICE: FREE"
    cv.text(W - 24 - cv.text_w(right, 2), 86, right, 2, GOLD)
    cv.hline(0, 114, W, GOLD, 4)


def lead_chart(cv, x, y, w, h):
    cv.rect(x, y, w, h, INK, 1)
    cv.fill(x + 1, y + 1, w - 2, h - 2, CARD)
    cv.text(x + 12, y + 8, "BITCOIN (BTC/USDT) - DAILY CLOSE", 1, GREY)
    gx, gy, gw, gh = x + 34, y + 26, w - 46, h - 62
    for i in range(5):
        yy = gy + gh * i // 4
        cv.hline(gx, yy, gw, LIGHT, 1)
        val = CHART_HI - (CHART_HI - CHART_LO) * i // 4
        cv.text(gx - 32, yy - 3, "$%dk" % (val // 1000), 1, GREY)
    pts = []
    for i, (lbl, v) in enumerate(CHART):
        px = gx + gw * i // (len(CHART) - 1)
        py = gy + gh - (v - CHART_LO) * gh // (CHART_HI - CHART_LO)
        pts.append((px, py))
    for i in range(len(pts) - 1):
        cv.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], RED, 3)
    for (px, py), (lbl, v) in zip(pts, CHART):
        cv.circle(px, py, 5, RED)
        cv.circle(px, py, 2, PAPER)
        if lbl == "3 Dec":
            cv.text_center(px, py + 10, "$%d" % v, 1, RED)
        else:
            cv.text_center(px, py - 16, "$%d" % v, 1, RED)
        cv.text_center(px, gy + gh + 6, lbl, 1, GREY)
    cv.text(x + 12, y + h - 20, "ETFs -$1.25bn in 2 days; Sat low $40,833",
            1, GREY)


def lead(cv):
    x, y, w, h = 24, 126, W - 48, 252
    cv.fill(x, y, w, h, CARD)
    cv.rect(x, y, w, h, INK, 2)
    cv.fill(x, y, w, 26, RED)
    cv.text(x + 12, y + 6, LEAD["kicker"], 2, PAPER)
    tx, tw = x + 16, 560
    yy = cv.para(tx, y + 38, LEAD["headline"], 3, INK, tw, 7 * 3 + 6)
    cv.hline(tx, yy + 6, tw, GOLD, 3)
    yy = cv.para(tx, yy + 16, LEAD["body"], 2, INK, tw, 7 * 2 + 5)
    cv.text(tx, y + h - 24, LEAD["source"], 1, GREY)
    lead_chart(cv, x + 600, y + 34, w - 616, h - 50)


def market_strip(cv, y):
    h = 56
    bw = (W - 48 - 4 * 8) // 5
    for i, (lbl, val, note) in enumerate(MARKET):
        x = 24 + i * (bw + 8)
        cv.fill(x, y, bw, h, NAVY if i == 0 else CARD)
        cv.rect(x, y, bw, h, INK, 1)
        c1 = PAPER if i == 0 else RED
        c2 = GOLD if i == 0 else GREY
        cv.text(x + 10, y + 6, lbl, 1, c2)
        cv.text(x + 10, y + 17, val, 3, c1)
        cv.text(x + 10, y + 43, note, 1, c2)


def story_card(cv, x, y, w, h, section, headline, body, source, ic):
    cv.fill(x, y, w, h, CARD)
    cv.rect(x, y, w, h, INK, 1)
    cv.fill(x + 1, y + 1, 64, h - 2, LIGHT)
    cv.vline(x + 65, y + 1, h - 2, GREY, 1)
    icon(cv, x + 2, y + (h - 64) // 2, ic, NAVY)
    tx, tw = x + 76, w - 88
    cv.text(tx, y + 7, section, 1, RED)
    yy = cv.para(tx, y + 20, headline, 2, INK, tw, 7 * 2 + 3)
    cv.para(tx, yy + 3, body, 1, INK, tw, 7 + 3)
    cv.text(tx, y + h - 13, source, 1, GREY)


def footer(cv):
    y = 992
    cv.hline(24, y, W - 48, INK, 2)
    cv.text(24, y + 8,
            "Compiled from the sources named on each story - 6 December 2026. "
            "Prices as of 03:52 UTC. Older events shown only as reported today.",
            1, GREY)
    cv.text(W - 24 - cv.text_w("THE WORLD IN ONE DAY", 1), y + 8,
            "THE WORLD IN ONE DAY", 1, GREY)


def build():
    cv = Canvas(W, H, PAPER)
    masthead(cv)
    lead(cv)
    market_strip(cv, 390)
    gx, gy = 24, 458
    cw, ch = (W - 48 - 12) // 2, 102
    for i, (sec, hl, body, src, ic) in enumerate(STORIES):
        x = gx + (i % 2) * (cw + 12)
        y = gy + (i // 2) * (ch + 4)
        story_card(cv, x, y, cw, ch, sec, hl, body, src, ic)
    footer(cv)
    return cv


def main():
    cv = build()
    out = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    n = write_png(cv, out)
    print("wrote %s (%d bytes, %dx%d)" % (out, n, W, H))
    if n > 1048576:
        raise SystemExit("FAIL: over 1 MiB cap")
    if W > 1024 or H > 1024:
        raise SystemExit("FAIL: over 1024 cap")


if __name__ == "__main__":
    main()
