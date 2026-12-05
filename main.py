#!/usr/bin/env python3
"""news-image-20261205: one image summing up the world's news of
Saturday 5 December 2026.

Pure Python 3 standard library (os, struct, zlib, math). No network,
no dependencies. Draws a 1024x1024 newspaper poster with a hand-built
5x7 bitmap font and writes it to /output/entry.png (or the directory
named by MAKEFUN_OUTPUT_DIR). Deterministic: two runs write identical
bytes (fixed zlib level, no timestamps anywhere in the file).

Every story on the poster happened, or was first reported, on
Saturday 5 December 2026, verified against the day's reporting
(BBC, Reuters, The Guardian, NYT, Al Jazeera, Le Monde, Horizon /
One Turn day summary). 50 stories: a climax panel on the Fujian
tunnel fire (26 dead), two panels on the Reko Diq hostages and the
Sarov nuclear-centre blast, a UTC timeline strip, three region
columns and a numbers strip.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font
# A 5x7 bitmap font, drawn from scratch for this entry. Each glyph is
# seven rows of five bits; "#" is ink, "." is empty. All poster text
# is set in capitals, so only capitals, digits and punctuation live here.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "~": ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
}

# ------------------------------------------------------------- palette
PAPER = (246, 241, 231)
INK = (20, 20, 20)
NAVY = (14, 42, 71)
NAVY_LT = (28, 66, 102)
NAVY_MD = (20, 54, 88)
RED = (176, 30, 36)
RED_DK = (112, 16, 22)
GOLD = (200, 155, 46)
GOLD_BG = (245, 226, 178)
TEAL = (15, 107, 92)
TEAL_DK = (10, 74, 64)
CREAM = (252, 248, 238)
GREY = (110, 110, 104)
RULE = (180, 172, 154)
WHITE = (255, 255, 255)
AMBER = (255, 176, 32)
SMOKE = (120, 120, 120)

# ------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for a in range(360):
            x = int(cx + r * math.cos(math.radians(a)))
            y = int(cy + r * math.sin(math.radians(a)))
            for dx in range(t):
                for dy in range(t):
                    self.set(x + dx, y + dy, c)

    def dots(self, x, y, w, h, c, step=9):
        """A halftone dot field, clipped to the given box."""
        for yy in range(y + 4, y + h - 3, step):
            for xx in range(x + 4, x + w - 3, step):
                if ((xx // step) + (yy // step)) % 2 == 0:
                    self.disc(xx, yy, 1, c)

    def text(self, x, y, s, scale, c):
        """Draw uppercase text; unknown chars become a blank."""
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return len(s) * 6 * scale

    def text_center(self, cx, y, s, scale, c):
        self.text(cx - self.text_w(s, scale) // 2, y, s, scale, c)


def wrap(s, max_chars):
    """Greedy word wrap; returns a list of lines."""
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

# ------------------------------------------------------------- stories
# 50 stories, all verified as happening or first reported on
# Saturday 5 December 2026. Climax 3 + 47 in three columns.
COL_A = [
    "KYIV HIT AGAIN: 2 KILLED FRIDAY NIGHT",
    "F-16 DOWN NEAR HORMUZ, PILOT RESCUED",
    "MI6: RUSSIA SABOTAGE AND KILLINGS",
    "FAKE MACRON-BURNHAM CALL DENOUNCED",
    "RUBIO: RUSSIA NOT SERIOUS ON PEACE",
    "UKRAINE GETS G20 INVITE, LAVROV TO MIAMI",
    "CHINA TESTED ARMED SATELLITE: REPORT",
    "JAPAN SCRAMBLES JETS OVER SENKAKU",
    "PAKISTAN OFFERS IRAN-US TALKS",
    "TRUMP: US IS MANAGING VENEZUELA",
    "CUBA LEAFLET PLANE OVER HAVANA",
    "HEZBOLLAH MARCHES IN BEIRUT",
    "GONZALEZ BACK FROM EXILE IN SPAIN",
    "ISRAEL BID TO OUST NETANYAHU ADVANCES",
    "HAITI, EL SALVADOR TROOPS TAKE BASE",
    "EU TROUBLED OVER UN LEBANON FINDINGS",
]
COL_B = [
    "BOLTON JAILED 6 MONTHS OVER FILES",
    "WALTZ NAMED WHITE HOUSE SPOKESMAN",
    "HUANG: 'I DON'T RECALL' 138 TIMES",
    "FORT HOOD: COURT WON'T BLOCK EXECUTION",
    "TRUMP PARDONS BILLIE HOLIDAY",
    "ICE AGENT SHOOTS MAN IN SAN ANTONIO",
    "PAPUA UNREST TOLL NOW 62",
    "TUNISIA BOAT SINKS: 23 DEAD, 4 CHILDREN",
    "MALANG BULLYING DEATH SPARKS RIOTS",
    "DELHI AIR STILL 'VERY POOR'",
    "BANGLADESH: TEAR DOWN BORDER FENCE",
    "CHANNEL GIRL WAS 11 AND TURKISH",
    "GAMBIA VOTES AS ECONOMY BITES",
    "SOMALIA CHOLERA AT 2026 HIGH",
    "YEMEN: 429,000 DISPLACED IN 4 MONTHS",
    "SYDNEY HEATWAVE OPENS FIRE SEASON",
]
COL_C = [
    "US JOBS -6,000; MARKETS FALL",
    "BITCOIN $45,194, NEAR 3-YEAR LOW",
    "LAGARDE TO LEAD WORLD ECONOMIC FORUM",
    "OECD CUTS ARGENTINA GROWTH TO 0.8%",
    "YEN 161.17 PER DOLLAR",
    "UK MINERS' PENSIONS GET 1.2BN GBP",
    "WOOLWORTHS BREACH: 14M RECORDS",
    "POST-QUANTUM FEARS HIT MARKETS",
    "CHROME TO DROP P-256 KEYS IN 2027",
    "DOORDASH HACK USED AI TOOLS",
    "CHELSEA 3-0 LIVERPOOL, BARCOLA SENT OFF",
    "VILLA 3-3 PALACE IN THRILLER",
    "SIXERS WIN 3RD WBBL TITLE",
    "PRETORIUS, 20, SWEEPS 100S IN ALL FORMATS",
    "SINDAROV HOLDS LEAD, GAME 9 DRAWN",
]

NUMBERS = ("THE DAY IN NUMBERS: 26 DEAD IN FUJIAN, 30 HOSTAGES, "
           "62 DEAD IN PAPUA, 23 DROWNED, 14M RECORDS, "
           "BITCOIN $45,194")

TIMELINE = [
    ("04:31", "BOLTON JAILED"),
    ("05:46", "REKO DIQ ATTACK"),
    ("06:07", "FORT HOOD"),
    ("06:28", "F-16 DOWN"),
    ("12:57", "MI6 DOHA SPEECH"),
    ("13:30", "MAN UTD FANS"),
    ("13:37", "CHANNEL GIRL"),
    ("14:25", "CHELSEA 3-0"),
]

FOOTER = ("ALL 50 STORIES HAPPENED OR WERE FIRST REPORTED 5 DECEMBER 2026  -  "
          "SOURCES: BBC, REUTERS, GUARDIAN, NYT, AL JAZEERA, LE MONDE, HORIZON")
MARKETS = ("MARKETS: S&P 500 7,297 -1.47% - NASDAQ 24,187 -2.37% - "
           "BRENT $91.63 - GOLD $3,783")


# ------------------------------------------------------------- layout
def draw_masthead(cv):
    cv.rect(0, 0, W, 96, NAVY)
    cv.rect(0, 96, W, 4, GOLD)
    # small globe mark at left
    cv.ring(52, 48, 30, GOLD, 3)
    cv.line(22, 48, 82, 48, GOLD)
    cv.line(52, 18, 52, 78, GOLD)
    cv.line(30, 26, 74, 70, GOLD)
    cv.line(74, 26, 30, 70, GOLD)
    cv.text(96, 14, "SATURDAY 5 DECEMBER 2026", 5, WHITE)
    cv.text(96, 58, "THE WORLD IN ONE IMAGE  -  50 STORIES  -  EVERY STORY "
                     "CHECKED AS 5 DEC 2026", 2, (200, 210, 225))


def draw_climax(cv):
    # ---- Fujian tunnel fire panel, left, dominant
    x, y, w, h = 16, 104, 600, 216
    cv.rect(x, y, w, h, RED_DK)
    cv.rect(x, y, w, 6, RED)
    cv.dots(x, y + 52, 330, 60, (140, 40, 44), 11)
    # headline across the full panel width, clear of the art below
    cv.text(x + 22, y + 12, "TUNNEL FIRE KILLS 26", 4, WHITE)
    # tunnel mouth at bottom right: dark arch, road, flame, smoke
    tx, ty = x + 400, y + 56
    cv.rect(tx, ty, 180, 110, (24, 8, 10))
    cv.disc(tx + 90, ty + 110, 45, (24, 8, 10))
    cv.rect(tx, ty + 110, 180, 18, (40, 40, 44))
    cv.hline(tx + 8, ty + 118, 164, GOLD, 3)
    for cx, cy, r in [(tx + 65, ty + 35, 24), (tx + 110, ty + 18, 28),
                      (tx + 90, ty + 8, 18)]:
        cv.disc(cx, cy, r, SMOKE)
    for ang in range(0, 360, 20):
        r = 30 if ang % 40 == 0 else 18
        ex = int(tx + 90 + r * math.cos(math.radians(ang)))
        ey = int(ty + 85 + r * math.sin(math.radians(ang)) * 0.7)
        cv.line(tx + 90, ty + 85, ex, ey, AMBER)
    cv.disc(tx + 90, ty + 85, 13, AMBER)
    cv.disc(tx + 90, ty + 85, 6, WHITE)
    cv.text(x + 22, y + 56, "FUJIAN, CHINA - TRUCK FIRE IN", 2, (255, 220, 120))
    cv.text(x + 22, y + 74, "HIGHWAY TUNNEL", 2, (255, 220, 120))
    cv.text(x + 22, y + 104, "MOSTLY SMOKE INHALATION", 2, WHITE)
    cv.text(x + 22, y + 122, "DRIVER ARRESTED", 2, WHITE)
    cv.text(x + 22, y + 152, "DEADLIEST ROAD CRASH OF THE", 2, (240, 220, 200))
    cv.text(x + 22, y + 170, "YEAR IN CHINA", 2, (240, 220, 200))

    # ---- Reko Diq panel, top right
    x2, w2 = 632, 376
    cv.rect(x2, y, w2, 104, NAVY)
    cv.rect(x2, y, w2, 6, GOLD)
    cv.text(x2 + 16, y + 10, "30 HOSTAGES SEIZED", 3, GOLD)
    cv.text(x2 + 16, y + 38, "REKO DIQ MINE, PAKISTAN", 2, WHITE)
    cv.text(x2 + 16, y + 56, "5 KILLED - BALOCH GUNMEN", 2, WHITE)
    cv.text(x2 + 16, y + 74, "AUSTRALIANS AMONG HOSTAGES", 2, (200, 210, 225))

    # ---- Sarov panel, bottom right
    y3 = y + 112
    cv.rect(x2, y3, w2, 104, TEAL_DK)
    cv.rect(x2, y3, w2, 6, TEAL)
    cv.text(x2 + 16, y3 + 10, "NUKE CENTRE BLAST", 3, WHITE)
    cv.text(x2 + 16, y3 + 38, "SAROV, RUSSIA - 5 DEAD", 2, (180, 230, 220))
    cv.text(x2 + 16, y3 + 56, "NO LEAK, KREMLIN SAYS", 2, WHITE)
    cv.text(x2 + 16, y3 + 74, "ARMS RESEARCH SITE HIT", 2, (200, 200, 200))


def draw_numbers(cv):
    y = 326
    cv.rect(0, y, W, 34, GOLD)
    lines = wrap(NUMBERS, 76)
    yy = y + 3
    for ln in lines:
        cv.text_center(W // 2, yy, ln, 2, NAVY)
        yy += 15


def draw_timeline(cv):
    y = 366
    cv.rect(0, y, W, 50, NAVY_MD)
    cv.text(16, y + 4, "THE DAY IN UTC", 2, GOLD)
    xs = [16, 270, 524, 778]
    for row in range(2):
        yy = y + 20 + row * 16
        for col in range(4):
            t, label = TIMELINE[row * 4 + col]
            cv.text(xs[col], yy, t, 2, GOLD)
            cv.text(xs[col] + 66, yy, label, 2, WHITE)


def draw_column(cv, x, w, heading, stories, y0):
    cv.rect(x, y0, w, 24, NAVY_LT)
    cv.text(x + 10, y0 + 4, heading, 2, WHITE)
    yy = y0 + 30
    for i, story in enumerate(stories):
        if i % 2 == 0:
            cv.rect(x, yy - 2, w, 31, CREAM)
        lines = wrap(story, 25)
        ly = yy
        for ln in lines[:2]:
            cv.text(x + 8, ly, ln, 2, INK)
            ly += 15
        yy += 31
    return yy


def draw_grid(cv):
    y0 = 424
    col_w = 320
    xs = [16, 352, 688]
    heads = ["WAR AND DIPLOMACY", "AMERICAS, ASIA AND AFRICA",
             "ECONOMY, TECH AND SPORT"]
    cols = [COL_A, COL_B, COL_C]
    for x, head, stories in zip(xs, heads, cols):
        draw_column(cv, x, col_w, head, stories, y0)
    cv.hline(16, y0 + 30 + 16 * 31 + 2, 992, RULE, 2)


def draw_footer(cv):
    y = 960
    cv.rect(0, y, W, 64, NAVY)
    lines = wrap(FOOTER, 84)
    yy = y + 5
    for ln in lines:
        cv.text_center(W // 2, yy, ln, 2, WHITE)
        yy += 15
    cv.text_center(W // 2, yy, MARKETS, 2, GOLD)

# ------------------------------------------------------------- PNG out
def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    cv = Canvas(W, H, PAPER)
    draw_masthead(cv)
    draw_climax(cv)
    draw_numbers(cv)
    draw_timeline(cv)
    draw_grid(cv)
    draw_footer(cv)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
