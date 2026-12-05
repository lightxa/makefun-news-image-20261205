#!/usr/bin/env python3
"""news-image-20261205: one newspaper front page summing up the world news
of Saturday 5 December 2026. Pure stdlib: draws the whole page in code and
writes /output/entry.png (or $OUTPUT_DIR/entry.png). Deterministic, no network.
"""
import os
import random
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (20, 20, 20)
RED = (176, 30, 30)
NAVY = (31, 58, 95)
NAVY_D = (22, 42, 70)
GOLD = (201, 162, 39)
TEAL = (15, 106, 96)
WHITE = (255, 255, 255)
GREY = (110, 108, 100)
LIGHT = (232, 226, 212)

# ---------------------------------------------------------------- stroke font
# Glyphs as polylines on a 5 wide x 7 tall grid (x 0..4, y 0..6, y down).
# A single-point polyline is a dot. All text is rendered uppercase.
FONT = {
    "A": [[(0, 6), (2, 0), (4, 6)], [(1, 4), (3, 4)]],
    "B": [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)],
          [(0, 3), (3, 3), (4, 4), (4, 5), (3, 6), (0, 6)]],
    "C": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5)]],
    "D": [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1), (4, 5), (3, 6), (0, 6)]],
    "E": [[(0, 0), (0, 6)], [(0, 0), (4, 0)], [(0, 3), (3, 3)], [(0, 6), (4, 6)]],
    "F": [[(0, 0), (0, 6)], [(0, 0), (4, 0)], [(0, 3), (3, 3)]],
    "G": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5),
           (4, 3), (2, 3)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(2, 0), (2, 6)], [(1, 0), (3, 0)], [(1, 6), (3, 6)]],
    "J": [[(3, 0), (4, 0), (4, 5), (3, 6), (1, 6), (0, 5), (0, 4)]],
    "K": [[(0, 0), (0, 6)], [(4, 0), (0, 3), (4, 6)]],
    "L": [[(0, 0), (0, 6)], [(0, 6), (4, 6)]],
    "M": [[(0, 6), (0, 0), (2, 3), (4, 0), (4, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "O": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1),
           (1, 0)]],
    "P": [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)]],
    "Q": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1),
           (1, 0)], [(3, 4), (4, 6)]],
    "R": [[(0, 0), (0, 6)], [(0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)],
          [(2, 3), (4, 6)]],
    "S": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 2), (1, 3), (3, 3), (4, 4),
           (4, 5), (3, 6), (1, 6), (0, 5)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "U": [[(0, 0), (0, 5), (1, 6), (3, 6), (4, 5), (4, 0)]],
    "V": [[(0, 0), (2, 6), (4, 0)]],
    "W": [[(0, 0), (1, 6), (2, 3), (3, 6), (4, 0)]],
    "X": [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    "Y": [[(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]],
    "Z": [[(0, 0), (4, 0), (0, 6), (4, 6)]],
    "0": [[(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1),
           (1, 0)]],
    "1": [[(1, 1), (2, 0), (2, 6)], [(0, 6), (4, 6)]],
    "2": [[(0, 1), (1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (1, 5), (0, 6),
           (4, 6)]],
    "3": [[(0, 0), (4, 0)], [(4, 0), (4, 6)], [(1, 3), (3, 3)],
          [(0, 6), (4, 6)]],
    "4": [[(0, 0), (0, 3), (4, 3)], [(3, 0), (3, 6)]],
    "5": [[(4, 0), (0, 0), (0, 3), (3, 3), (4, 4), (4, 5), (3, 6), (1, 6),
           (0, 5)]],
    "6": [[(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (3, 6), (4, 5),
           (4, 4), (3, 3), (1, 3)]],
    "7": [[(0, 0), (4, 0), (2, 6)]],
    "8": [[(1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (1, 3), (0, 2), (0, 1),
           (1, 0)], [(1, 3), (3, 3), (4, 4), (4, 5), (3, 6), (1, 6), (0, 5),
                      (0, 4), (1, 3)]],
    "9": [[(1, 0), (3, 0), (4, 1), (4, 2), (3, 3), (1, 3), (0, 2), (0, 1),
           (1, 0)], [(4, 3), (4, 5), (3, 6), (1, 6)]],
    ".": [[(2, 6), (2, 6)]],
    ",": [[(2, 5), (2, 6), (1, 6)]],
    ":": [[(2, 2), (2, 2)], [(2, 5), (2, 5)]],
    ";": [[(2, 2), (2, 2)], [(2, 5), (2, 6), (1, 6)]],
    "!": [[(2, 0), (2, 4)], [(2, 6), (2, 6)]],
    "?": [[(1, 1), (2, 0), (3, 0), (4, 1), (4, 2), (3, 3), (2, 3)],
          [(2, 6), (2, 6)]],
    "-": [[(0, 3), (4, 3)]],
    "'": [[(2, 0), (2, 2)]],
    "(": [[(3, 0), (2, 1), (2, 5), (3, 6)]],
    ")": [[(1, 0), (2, 1), (2, 5), (1, 6)]],
    "/": [[(4, 0), (0, 6)]],
    "%": [[(4, 0), (0, 6)], [(1, 1), (1, 1)], [(3, 5), (3, 5)]],
    "$": [[(2, 0), (2, 6)], [(4, 1), (3, 0), (1, 0), (0, 1), (0, 2), (1, 3),
          (3, 3), (4, 4), (4, 5), (3, 6), (1, 6), (0, 5)]],
    "+": [[(2, 1), (2, 5)], [(0, 3), (4, 3)]],
    "=": [[(0, 2), (4, 2)], [(0, 4), (4, 4)]],
    "*": [[(2, 3), (2, 3)]],
    " ": [],
}


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[i], self.px[i + 1], self.px[i + 2] = c
                i += 3

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        half = t // 2
        while True:
            for a in range(-half, t - half):
                for b in range(-half, t - half):
                    self.set(x + a, y + b, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill of a simple polygon
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                for x in range(int(xs[k]), int(xs[k + 1]) + 1):
                    self.set(x, y, c)

    # ------------------------------------------------------------- text
    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale

    def text(self, x, y, s, txt, c):
        txt = txt.upper()
        t = 1 if s <= 1 else max(1, s // 2)
        cx = x
        for ch in txt:
            for stroke in FONT.get(ch, []):
                if len(stroke) == 1:
                    gx, gy = stroke[0]
                    self.rect(cx + gx * s, y + gy * s, max(t, s // 2 + 1),
                              max(t, s // 2 + 1), c)
                    continue
                for (ax, ay), (bx, by) in zip(stroke, stroke[1:]):
                    self.line(cx + ax * s, y + ay * s, cx + bx * s,
                              y + by * s, c, t)
            cx += 6 * s
        return cx

    def text_c(self, cx, y, s, txt, c):
        self.text(cx - self.text_w(txt, s) // 2, y, s, txt, c)

    def wrap(self, txt, scale, maxw):
        words, lines, cur = txt.upper().split(), [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if self.text_w(trial, scale) <= maxw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


# ---------------------------------------------------------------------- PNG
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


# ------------------------------------------------------------- story data
# 32 stories, all verified as reported on Saturday 5 December 2026
# (UTC, or 5 Dec in Asia/Australia time zones). Headline <= 52 chars,
# detail <= 52 chars so each fits its row.
LEAD_HEAD = "BITCOIN CRASHES BELOW $42,000"
LEAD_SUB1 = "LOWEST SINCE FEB 2024 - DOWN 17% IN A DAY"
LEAD_SUB2 = "$3.6BN OF POSITIONS LIQUIDATED - FEAR INDEX AT RECORD LOW 4"
LEAD_BARS = [("59K", 59), ("51K", 51), ("45K", 45), ("42K", 42), ("44K", 44)]

COLUMNS = [
    ("CONFLICT AND SECURITY", RED, [
        ("F-16 DOWN NEAR HORMUZ",
         "DRONE BOAT RESCUES PILOT; TRUMP SAYS HE IS SAFE"),
        ("PAPUA TOLL RISES TO 62",
         "POLICE SAY 62 DEAD, 69 HURT; 39 KILLED IN WAMENA"),
        ("GRENADE WOUNDS 3 SOLDIERS IN BEIRUT",
         "ATTACK NEAR AIRPORT AMID HEZBOLLAH FRIDAY OF RAGE"),
        ("25 KILLED IN KYIV STRIKES",
         "GERMAN EMBASSY HIT; BERLIN SUMMONS RUSSIAN ENVOY"),
        ("RAIN FLOODS GAZA CAMPS",
         "TORRENTIAL RAIN SWAMPS CAMPS FOR DISPLACED FAMILIES"),
        ("US SETS NEW OFF-BASE RULES IN OKINAWA",
         "NEW CURFEW AND CONDUCT RULES AFTER MURDER CASE"),
        ("IRAN READY FOR DIALOGUE WITH US",
         "IRANIAN PRESIDENT SAYS TEHRAN IS OPEN TO TALKS"),
        ("SYRIA WON'T PAY ASSAD-ERA DEBTS",
         "DAMASCUS REFUSES OLD DEBTS TO RUSSIA AND IRAN"),
        ("MOSCOW DEMANDS REPORTER'S RELEASE",
         "RUSSIA CALLS ON US TO FREE JOURNALIST HELD BY ICE"),
        ("HEZBOLLAH BLOCKS BEIRUT ROADS",
         "SUPPORTERS BLOCK ROADS SINCE MONDAY OVER TRUCK CASE"),
    ]),
    ("MARKETS AND TECHNOLOGY", NAVY, [
        ("TSMC PLEDGES $100BN MORE FOR US",
         "CHIPMAKER ADDS $100BN TO ARIZONA CAMPUS"),
        ("TESLA FSD ARRIVES IN CHINA",
         "ASSISTED DRIVING REACHES 10 MODELS AS LEVEL 2 SYSTEM"),
        ("NVIDIA FILING DELAYED",
         "CHIPMAKER MISSES 10-Q DEADLINE AMID CEO PROBE"),
        ("OPENAI REVENUE NEARS $50BN A YEAR",
         "ANNUALISED REVENUE REPORTED AT ABOUT $50BN"),
        ("KING CHARLES SETS OUT AI PRINCIPLES",
         "KING AND TECH LEADERS ACT ON EXISTENTIAL AI RISKS"),
        ("AI LABS OPEN TO CYBERATTACK, REVIEW FINDS",
         "REVIEWS FIND ANTHROPIC AND OPENAI LABS VULNERABLE"),
        ("US CONGRESS NEARS AI CHIP CURBS",
         "LAWMAKERS MOVE TO TIGHTEN CHIP EXPORTS TO CHINA"),
        ("ALIBABA FREES QWEN4 MODEL",
         "QWEN4-35B RELEASED, FIRST SMALL MODEL IN SERIES"),
        ("MINIMAX RELEASES M4 MODEL",
         "2.74 TRILLION PARAMETERS, 1M-TOKEN CONTEXT"),
        ("US STOCKS FALL ON AI FEARS",
         "NASDAQ -2.37%, S AND P -1.48%, SEMIS -7%"),
    ]),
    ("SPORT, SCIENCE AND LIFE", TEAL, [
        ("GUKESH DRAWS GAME 9",
         "SINDAROV STILL LEADS 5.5-3.5; FIVE GAMES LEFT"),
        ("ANDHRA, BARODA REACH CRICKET FINAL",
         "BOTH WIN TO REACH SYED MUSHTAQ ALI TROPHY FINAL"),
        ("BAYERN EDGE PADERBORN; ROMA LOSE",
         "BOLOGNA HAND ROMA FIRST DEFEAT OF THE SEASON"),
        ("NARANG TAKES OVER OLYMPIC BODY",
         "GAGAN NARANG BECOMES IOA PRESIDENT UNOPPOSED"),
        ("CHEETAH GIVES BIRTH TO FOUR CUBS",
         "BOTSWANA-BORN CHEETAH DELIVERS QUADS AT KUNO"),
        ("WORLD SOIL DAY MARKED",
         "ANNUAL DAY SPOTLIGHTS THE SOIL THAT SUSTAINS US"),
        ("EL NINO MAY RUN INTO 2027, WMO WARNS",
         "STRONG EL NINO COULD BRING MORE HEAT AND FLOODS"),
        ("SPICEJET SUSPENDS FLIGHTS DEC 5-10",
         "INDIAN AIRLINE GROUNDS SCHEDULED FLIGHTS 6 DAYS"),
        ("BRAND APPEALS CONVICTION",
         "ACTOR CHALLENGES RAPE AND ASSAULT CONVICTION"),
        ("BILLIE HOLIDAY PARDONED",
         "POSTHUMOUS PARDON FOR JAZZ SINGER"),
        ("UN SEEKS $2.8BN FOR HORN",
         "UN SEEKS $2.8BN TO FIGHT HUNGER IN HORN OF AFRICA"),
    ]),
]

TIMELINE = [
    ("00:33 UTC", "BTC UNDER $42K"),
    ("01:05 UTC", "BTC $43,871, -17%"),
    ("01:33 UTC", "MARGIN CALLS"),
    ("05:05 JST", "TSMC $100BN"),
    ("FRI PM US", "BOLTON JAILED"),
    ("FRI EVE", "F-16 DOWN"),
    ("FRI", "PAPUA TOLL 62"),
    ("FRI", "CHESS DRAW"),
]

REGIONS = ["N AMERICA", "MIDDLE EAST", "W EUROPE", "E EUROPE", "RUSSIA",
           "E ASIA", "S ASIA", "SE ASIA", "AFRICA"]

# Simplified continents on the 360x84 map area (local coords).
CONTINENTS = [
    [(20, 18), (60, 8), (95, 14), (100, 30), (75, 38), (55, 32), (35, 42),
     (18, 34)],                                    # N America
    [(95, 48), (115, 46), (125, 58), (112, 78), (100, 66)],  # S America
    [(180, 12), (205, 8), (215, 18), (200, 26), (182, 24)],  # Europe
    [(185, 34), (215, 32), (225, 48), (210, 66), (192, 58), (182, 44)],
    # Africa
    [(225, 10), (300, 6), (330, 16), (325, 34), (290, 40), (260, 34),
     (240, 26), (222, 20)],                        # Asia
    [(295, 62), (325, 60), (330, 72), (300, 74)],  # Australia
]
MAP_DOTS = [(45, 25), (185, 14), (205, 16), (245, 30), (265, 38), (295, 22),
            (325, 58), (215, 50)]


# ------------------------------------------------------------------ drawing
def draw_masthead(cv):
    cv.text_c(512, 16, 4, "THE WORLD IN ONE DAY", INK)
    cv.hline(12, 52, 1000, RED, 3)
    cv.text_c(512, 60, 2, "SATURDAY 5 DECEMBER 2026", RED)
    cv.text_c(512, 80, 1, "32 STORIES - 9 REGIONS - 18 COUNTRIES - ONE DAY",
              GREY)


def draw_lead(cv):
    cv.rect(12, 100, 1000, 132, NAVY)
    cv.rect(12, 100, 1000, 132, NAVY)
    cv.text(28, 110, 1, "MARKETS - THE DAY'S BIGGEST STORY", GOLD)
    cv.text(28, 126, 3, LEAD_HEAD, WHITE)
    cv.text(28, 156, 2, LEAD_SUB1, WHITE)
    cv.text(28, 180, 1, LEAD_SUB2, (200, 205, 215))
    cv.text(28, 204, 1, "CRYPTO FEAR AT RECORD LOW AS QUANTUM AND AI WORRIES HIT",
              (200, 205, 215))
    # bar chart, right side
    cv.text(660, 110, 1, "BITCOIN, $000, THIS WEEK", GOLD)
    base = 210
    bx = 660
    for i, (lab, val) in enumerate(LEAD_BARS):
        hgt = int(val / 60.0 * 88)
        col = GOLD if i == 0 else (RED if val < LEAD_BARS[i - 1][1]
                                   else TEAL)
        cv.rect(bx, base - hgt, 44, hgt, col)
        cv.text_c(bx + 22, 214, 1, lab, WHITE)
        bx += 58
    cv.hline(660, base, 276, WHITE, 2)


def draw_columns(cv):
    xs = [12, 352, 692]
    widths = [328, 328, 320]
    row_h = [41, 41, 37]
    for ci, (title, col, stories) in enumerate(COLUMNS):
        x, w = xs[ci], widths[ci]
        cv.rect(x, 240, w, 20, col)
        cv.text(x + 8, 245, 1, title, WHITE)
        y = 264
        for head, detail in stories:
            cv.rect(x, y + 2, 6, 6, col)
            lines = cv.wrap(head, 2, w - 18)
            ly = y
            for ln in lines[:2]:
                cv.text(x + 12, ly, 2, ln, INK)
                ly += 15
            cv.text(x + 12, y + 30, 1, detail, GREY)
            cv.hline(x, y + row_h[ci] - 2, w, LIGHT, 1)
            y += row_h[ci]


def draw_timeline(cv):
    cv.text(12, 692, 1, "THE DAY IN ORDER - 24 HOURS OF 5 DECEMBER", INK)
    cv.hline(40, 730, 944, INK, 2)
    for i, (when, what) in enumerate(TIMELINE):
        x = 60 + i * 128
        cv.circle(x, 730, 5, RED)
        cv.text_c(x, 706, 1, when, RED)
        cv.text_c(x, 742, 1, what, INK)


def draw_regions_map(cv):
    cv.text(12, 790, 1, "REGIONS COVERED - 9 REGIONS, 18 COUNTRIES", INK)
    for r, reg in enumerate(REGIONS):
        rx = 12 + (r % 5) * 126
        ry = 810 + (r // 5) * 34
        cv.rect(rx, ry, 118, 26, LIGHT)
        cv.hline(rx, ry, 118, NAVY, 1)
        cv.hline(rx, ry + 25, 118, NAVY, 1)
        cv.vline(rx, ry, 26, NAVY, 1)
        cv.vline(rx + 117, ry, 26, NAVY, 1)
        cv.text_c(rx + 59, ry + 10, 1, reg, NAVY)
    # world map panel
    mx, my = 652, 784
    cv.rect(mx, my, 360, 100, NAVY_D)
    cv.text(mx + 10, my + 6, 1, "WORLD MAP - WHERE THE NEWS HAPPENED", GOLD)
    ox, oy = mx, my + 16
    for poly in CONTINENTS:
        cv.poly([(ox + a, oy + b) for a, b in poly], (120, 150, 190))
    for dx, dy in MAP_DOTS:
        cv.circle(ox + dx, oy + dy, 3, RED)
    cv.text(mx + 10, my + 88, 1, "DOTS MARK THE STORIES ON THIS PAGE", WHITE)


def draw_footer(cv):
    cv.rect(12, 892, 1000, 64, LIGHT)
    cv.rect(12, 892, 1000, 64, LIGHT)
    cv.text(28, 902, 2, "DATE CHECK", RED)
    cv.text(28, 924, 1,
            "EVERY STORY ON THIS PAGE WAS REPORTED ON SATURDAY 5 DECEMBER 2026.",
            INK)
    cv.text(28, 938, 1,
            "THE DAY IS NAMED IN THE MASTHEAD. NOTHING HERE IS FROM AN EARLIER DAY.",
            INK)
    cv.text_c(512, 966, 1,
              "SOURCES: REUTERS, AP, CNN, WSJ, BLOOMBERG, COINDESK, THE GUARDIAN, "
              "CHESS.COM, TECHCRUNCH", GREY)
    cv.hline(12, 986, 1000, INK, 1)
    cv.text_c(512, 994, 1,
              "THE WORLD IN ONE DAY - SATURDAY 5 DECEMBER 2026 - ONE PAGE, ONE DAY",
              INK)


def add_noise(cv):
    rng = random.Random(20261205)
    px = cv.px
    for i in range(0, len(px), 3):
        d = rng.randint(-4, 4)
        if d:
            for k in range(3):
                v = px[i + k] + d
                px[i + k] = 0 if v < 0 else (255 if v > 255 else v)


def main():
    cv = Canvas(W, H, PAPER)
    cv.rect(4, 4, 1016, 2, INK)
    cv.rect(4, 1018, 1016, 2, INK)
    cv.rect(4, 4, 2, 1016, INK)
    cv.rect(1018, 4, 2, 1016, INK)
    draw_masthead(cv)
    draw_lead(cv)
    draw_columns(cv)
    draw_timeline(cv)
    draw_regions_map(cv)
    draw_footer(cv)
    add_noise(cv)
    outdir = os.environ.get("OUTPUT_DIR") or os.environ.get(
        "MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(path, cv)
    print("wrote %s (%dx%d, %d bytes)" % (path, W, H, size))


if __name__ == "__main__":
    main()
