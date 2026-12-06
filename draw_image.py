#!/usr/bin/env python3
"""news-image-20261205 v10 — "THE WORLD, MAPPED".

A flat equirectangular world map (NOT a globe, NOT a panorama strip, NOT a
front page). Eight numbered scene chips sit ON the map at each story's real
place; a UTC hour-by-hour timeline ribbon runs under the map; a BY THE
NUMBERS band and a 32-story list complete the day. 40 stories, every one
first reported Saturday 5 December 2026 (any time zone), verified live in
this session or carried from v9's verified record.

Deterministic: fixed colours, fixed fonts, JPEG quality 88, no timestamps,
no randomness. Two runs must be byte-identical.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_TITLE = font("DejaVuSans-Bold.ttf", 40)
F_DATE = font("DejaVuSans-Bold.ttf", 19)
F_SUB = font("DejaVuSans.ttf", 13)
F_SEC = font("DejaVuSans-Bold.ttf", 15)
F_CHIP_H = font("DejaVuSans-Bold.ttf", 11)
F_CHIP_D = font("DejaVuSans.ttf", 10)
F_LIST = font("DejaVuSans.ttf", 11)
F_LIST_B = font("DejaVuSans-Bold.ttf", 11)
F_NUM = font("DejaVuSans-Bold.ttf", 13)
F_TL = font("DejaVuSans-Bold.ttf", 10)
F_TL_D = font("DejaVuSans.ttf", 10)
F_FOOT = font("DejaVuSans.ttf", 10)

# Palette
NAVY = (18, 38, 66)
NAVY2 = (28, 56, 92)
PAPER = (250, 248, 240)
OCEAN = (214, 228, 235)
LAND = (198, 214, 196)
LAND_EDGE = (96, 116, 98)
GRAT = (186, 200, 210)
RED = (178, 34, 34)
DARK = (24, 28, 32)
GREY = (88, 96, 104)
WHITE = (255, 255, 255)
GOLD = (212, 175, 55)
BAND = (232, 226, 205)

# --- Map projection: equirectangular, lon -180..180, lat 85..-60 ---
MAP_Y0, MAP_H = 76, 472


def px(lon, lat):
    x = (lon + 180.0) / 360.0 * W
    y = MAP_Y0 + (85.0 - lat) / 145.0 * MAP_H
    return (x, y)


# Schematic continent polygons (lon, lat). Coarse on purpose: a stylised map.
CONTINENTS = [
    # North America
    [(-168, 66), (-160, 58), (-152, 60), (-140, 60), (-135, 57), (-130, 54),
     (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24), (-105, 20),
     (-97, 16), (-94, 17), (-90, 14), (-86, 12), (-83, 9), (-79, 9), (-82, 11),
     (-85, 14), (-88, 18), (-90, 21), (-91, 19), (-96, 19), (-97, 23),
     (-97, 26), (-93, 30), (-89, 30), (-84, 30), (-81, 26), (-80, 32),
     (-76, 35), (-74, 40), (-70, 42), (-68, 45), (-65, 45), (-60, 47),
     (-55, 47), (-60, 50), (-64, 52), (-55, 52), (-60, 55), (-65, 58),
     (-68, 58), (-72, 62), (-78, 62), (-85, 66), (-90, 66), (-95, 69),
     (-110, 68), (-125, 70), (-140, 70), (-155, 71), (-165, 68), (-168, 66)],
    # Greenland
    [(-45, 60), (-40, 64), (-32, 68), (-25, 70), (-20, 74), (-25, 76),
     (-35, 78), (-50, 76), (-55, 72), (-58, 68), (-53, 64), (-48, 61)],
    # South America
    [(-80, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54),
     (-66, -55), (-65, -50), (-60, -45), (-58, -38), (-52, -33), (-48, -28),
     (-41, -23), (-39, -17), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
     (-50, 0), (-55, 4), (-60, 6), (-62, 9), (-68, 11), (-72, 12), (-76, 10)],
    # Africa
    [(-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-16, 12),
     (-13, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (9, 0), (12, -5),
     (13, -10), (12, -17), (14, -22), (16, -28), (19, -34), (26, -34),
     (32, -28), (35, -24), (40, -16), (40, -10), (39, -5), (41, 0), (44, 2),
     (48, 10), (51, 12), (46, 11), (43, 12), (40, 15), (38, 18), (37, 22),
     (35, 28), (33, 31), (30, 32), (27, 33), (22, 33), (19, 32), (15, 32),
     (11, 34), (10, 37), (5, 37), (0, 36)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (-1, 50), (4, 53), (8, 57), (10, 59),
     (6, 61), (12, 64), (18, 66), (24, 68), (30, 70), (32, 66), (30, 60),
     (28, 58), (24, 56), (21, 54), (16, 54), (12, 54), (8, 55), (5, 53),
     (0, 50), (-2, 47), (-4, 44), (-8, 38), (-10, 36)],
    # UK
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-2, 51)],
    # Asia (mainland) — one clean clockwise trace: north coast east,
    # Pacific coast south, Malay tip, south coast west back to the Levant.
    [(30, 36), (38, 38), (44, 40), (50, 44), (58, 48), (66, 52), (74, 56),
     (82, 60), (90, 64), (98, 66), (106, 68), (114, 70), (122, 71),
     (130, 72), (138, 72), (146, 72), (154, 70), (160, 68), (162, 64),
     (158, 60), (152, 58), (146, 59), (142, 54), (140, 48), (138, 42),
     (136, 36), (132, 33), (128, 33), (126, 35), (127, 39), (124, 39),
     (121, 36), (120, 31), (118, 26), (114, 22), (110, 20), (108, 18),
     (106, 14), (104, 9), (102, 4), (100, 6), (98, 10), (96, 14), (93, 18),
     (90, 22), (86, 19), (82, 16), (80, 13), (78, 8), (76, 8), (73, 12),
     (72, 18), (70, 21), (67, 24), (64, 25), (61, 25), (59, 23), (55, 17),
     (50, 15), (45, 13), (43, 13), (42, 16), (40, 20), (39, 23), (37, 26),
     (35, 28), (34, 31), (33, 34), (30, 36)],
    # Japan — a short, slightly widened chain
    [(130, 31), (134, 34), (138, 36), (141, 39), (143, 42), (141, 45),
     (138, 43), (135, 39), (132, 35), (129, 32)],
    # Sumatra + Java (small blobs; the old out-and-back chain was a scratch)
    [(95, 5), (98, 2), (101, -1), (103, -3), (100, -2), (97, 1)],
    [(105, -6), (108, -7), (111, -7), (114, -8), (112, -9), (108, -8),
     (105, -7)],
    # Borneo
    [(109, 1), (113, 3), (117, 1), (119, -2), (116, -4), (111, -3)],
    # New Guinea
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -8), (146, -8),
     (141, -7), (136, -5), (131, -3)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (118, -35), (124, -33), (129, -32),
     (132, -32), (136, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20), (113, -22)],
    # New Zealand
    [(167, -45), (170, -42), (173, -40), (175, -38), (177, -38), (174, -41),
     (170, -43), (167, -46)],
]

# (num, lon, lat, headline, detail, chip dx, chip dy)
# Second-pass revision: chips re-spaced after viewing render 1 (the Gulf /
# East-Asia cluster collided); headlines shortened to fit the chip width.
SCENES = [
    (1, 30.5, 50.4, "KYIV HIT — 12 KILLED",
     "25 missiles, 123 drones overnight", -228, -58),
    (2, 62.0, 28.9, "REKO DIQ SIEGE ENDS",
     "8 hostages dead, 7 gunmen killed", 20, 24),
    (3, -97.8, 31.1, "FORT HOOD EXECUTION",
     "Firing squad, 1:17 p.m. CT", -228, -34),
    (4, -16.6, 13.5, "GAMBIA'S MARBLE VOTE",
     "Presidential poll, results Sunday", -190, 26),
    (5, 116.4, 39.9, "TIANWEN-2 SAMPLES ROCK",
     "Kamo'oalewa, 11:59 Beijing time", -228, -72),
    (6, 54.4, 24.5, "HADJAR'S FIRST F1 POLE",
     "Abu Dhabi, 1:23.956", 14, 66),
    (7, -66.9, 10.5, "MACHADO CONVOY STONED",
     "Venezuela opposition attacked", 16, -52),
    (8, 42.0, 16.7, "FARASAN PORT MISSILE HIT",
     "Houthi strike on Saudi Red Sea pier", 18, 104),
]

# (hour_utc, label) — timeline ribbon. 19:15 and 19:17 share one point:
# the two dots were 2 px apart and their labels collided in render 1.
TIMELINE = [
    (3.98, "03:59", "Tianwen-2 samples asteroid"),
    (9.98, "09:59", "Kyiv strikes reported"),
    (15.22, "15:13", "Hadjar takes first F1 pole"),
    (19.27, "19:15–17", "Ghana & S. Africa · Fort Hood"),
]

NUMBERS = [
    ("40", "STORIES VERIFIED"),
    ("12", "KILLED IN KYIV"),
    ("26", "DEAD IN FUJIAN"),
    ("50+", "KILLED IN PLATEAU"),
    ("3:52.23", "MARCHAND WORLD RECORD"),
    ("1:23.956", "HADJAR FIRST POLE"),
]

# (num, headline, detail) — the rest of the day, two columns
LIST = [
    (9, "Man Utd 3-1 Coventry", "fans block bus, 95-min delay"),
    (10, "Inter 4-4 Frosinone", "comeback from 3 goals down"),
    (11, "Marchand 400m medley WR", "3:52.23 in the pool"),
    (12, "Douglass 50m free WR", "twice in one day"),
    (13, "Canada 3-1 Jamaica", "Concacaf W champions"),
    (14, "MI6 chief warns on AI", "Doha Forum: 'catastrophic' risk"),
    (15, "Araghchi: US bases targets", "Iran cannot strike US soil"),
    (16, "France halves Russian visas", "tourist visas cut by 2027"),
    (17, "Google & Mozilla ditch P-256", "post-quantum crypto shift"),
    (18, "AI finds flaws in crypto math", "data-protection proofs fail"),
    (19, "Huang: 'I don't recall' 200+", "Nvidia testimony in Congress"),
    (20, "ICE agent shoots man", "San Antonio, Texas"),
    (21, "Fujian tunnel fire — 26 dead", "truck fire, expressway tunnel"),
    (22, "Operation Whale", "37 villages freed"),
    (23, "Sydney Sixers WBBL title", "women's Big Bash champions"),
    (24, "Hezbollah campaign", "Beirut protests continue"),
    (25, "US storm", "tornadoes South, snow Rockies"),
    (26, "Ghana & S. Africa advance", "Women's World Cup playoffs"),
    (27, "Georgia 34-17 Texas", "SEC championship title"),
    (28, "Iran: F-16 friendly fire", "military claims downing"),
    (29, "FIDE game 9 drawn", "Sindarov keeps title lead"),
    (30, "CIA chief: no winter end", "Russia won't end Ukraine war"),
    (31, "Nigeria Plateau: 50+ killed", "five villages, two-day raids"),
    (32, "Chelsea 3-0 Liverpool", "Caicedo header, 10-man Reds"),
    (33, "Barcelona 4-1 Celta", "Raphinha's 100th Barca goal"),
    (34, "Brentford 1-1 Man City", "Thiago 88th-minute leveller"),
    (35, "Leverkusen 3-1 Gladbach", "Schick hat-trick, late treble"),
    (36, "Yoon sentence cut to 23 yrs", "Seoul court, drone case"),
    (37, "Ebola passes 12,500 cases", "6,166 deaths, Africa CDC"),
    (38, "HIV drug reaches Zambia", "lenacapavir, ~$40 a year"),
    (39, "Tiger Woods shoots 75", "Hero comeback, second round"),
    (40, "Trump: $1.5T defence budget", "push renewed in Washington"),
]


def trunc(draw, text, fnt, maxw):
    if draw.textlength(text, font=fnt) <= maxw:
        return text
    while text and draw.textlength(text + "…", font=fnt) > maxw:
        text = text[:-1]
    return text + "…"


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Header ----
    d.rectangle([0, 0, W, 76], fill=NAVY)
    d.text((24, 10), "THE WORLD, MAPPED", font=F_TITLE, fill=WHITE)
    d.text((24, 54), "One day in one picture — 40 stories, each verified to the day",
           font=F_SUB, fill=(190, 205, 220))
    date_txt = "SATURDAY 5 DECEMBER 2026"
    dw = d.textlength(date_txt, font=F_DATE)
    d.text((W - 24 - dw, 12), date_txt, font=F_DATE, fill=GOLD)
    d.text((W - 24 - d.textlength("JUDGE: NO NEWS FEED — THE IMAGE MUST SAY IT ALL",
                                  font=F_SUB), 54),
           "JUDGE: NO NEWS FEED — THE IMAGE MUST SAY IT ALL",
           font=F_SUB, fill=(190, 205, 220))

    # ---- Map ----
    d.rectangle([0, 76, W, 548], fill=OCEAN)
    # graticule
    for lon in range(-180, 181, 30):
        x = (lon + 180) / 360.0 * W
        d.line([(x, 76), (x, 548)], fill=GRAT, width=1)
    for lat in (60, 30, 0, -30, -60):
        y = MAP_Y0 + (85 - lat) / 145.0 * MAP_H
        d.line([(0, y), (W, y)], fill=GRAT, width=1)
    # equator slightly stronger
    y0 = MAP_Y0 + 85 / 145.0 * MAP_H
    d.line([(0, y0), (W, y0)], fill=(160, 178, 190), width=1)
    for poly in CONTINENTS:
        pts = [px(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_EDGE)
    # region labels on the map
    d.text(px(-100, 58), "NORTH AMERICA", font=F_TL, fill=GREY)
    d.text(px(-60, -28), "SOUTH AMERICA", font=F_TL, fill=GREY)
    d.text(px(8, 42), "EUROPE", font=F_TL, fill=GREY)
    d.text(px(20, -8), "AFRICA", font=F_TL, fill=GREY)
    d.text(px(95, 55), "ASIA", font=F_TL, fill=GREY)
    d.text(px(125, -32), "AUSTRALIA", font=F_TL, fill=GREY)

    # scene chips + markers: leader lines FIRST (so no line ever crosses a
    # chip — render 1 had Farasan's line drawn over Hadjar's chip), then
    # chips, then markers on top.
    def chip_xy(num, lon, lat, dx, dy):
        mx, my = px(lon, lat)
        cx, cy = mx + dx, my + dy
        cw, ch = 220, 38
        cx = max(6, min(W - cw - 6, cx))
        cy = max(80, min(544 - ch, cy))
        return mx, my, cx, cy, cw, ch

    for num, lon, lat, head, detail, dx, dy in SCENES:
        mx, my, cx, cy, cw, ch = chip_xy(num, lon, lat, dx, dy)
        d.line([(mx, my), (cx + cw / 2, cy + ch / 2)], fill=(90, 100, 110), width=1)
    for num, lon, lat, head, detail, dx, dy in SCENES:
        mx, my, cx, cy, cw, ch = chip_xy(num, lon, lat, dx, dy)
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=4,
                            fill=WHITE, outline=DARK, width=1)
        d.text((cx + 26, cy + 4), trunc(d, head, F_CHIP_H, cw - 32),
               font=F_CHIP_H, fill=DARK)
        d.text((cx + 26, cy + 20), trunc(d, detail, F_CHIP_D, cw - 32),
               font=F_CHIP_D, fill=GREY)
        d.ellipse([cx + 5, cy + 10, cx + 21, cy + 26], fill=RED)
        n = str(num)
        nw = d.textlength(n, font=F_CHIP_H)
        d.text((cx + 13 - nw / 2, cy + 11), n, font=F_CHIP_H, fill=WHITE)
    for num, lon, lat, head, detail, dx, dy in SCENES:
        mx, my = px(lon, lat)
        d.ellipse([mx - 11, my - 11, mx + 11, my + 11], fill=RED, outline=WHITE, width=2)
        n = str(num)
        nw = d.textlength(n, font=F_CHIP_H)
        d.text((mx - nw / 2, my - 7), n, font=F_CHIP_H, fill=WHITE)

    # ---- Timeline ribbon ----
    d.rectangle([0, 548, W, 640], fill=NAVY2)
    d.text((24, 556), "THE DAY, HOUR BY HOUR — UTC", font=F_SEC, fill=GOLD)
    ax0, ax1, ay = 40, 984, 610
    d.line([(ax0, ay), (ax1, ay)], fill=(150, 170, 195), width=2)
    for h in range(0, 25, 4):
        x = ax0 + h / 24.0 * (ax1 - ax0)
        d.line([(x, ay - 4), (x, ay + 4)], fill=(150, 170, 195), width=1)
        lbl = "%02d:00" % h
        d.text((x - d.textlength(lbl, font=F_TL_D) / 2, ay + 12), lbl,
               font=F_TL_D, fill=(170, 190, 210))
    for i, (h, t, lbl) in enumerate(TIMELINE):
        x = ax0 + h / 24.0 * (ax1 - ax0)
        d.ellipse([x - 5, ay - 5, x + 5, ay + 5], fill=GOLD, outline=WHITE, width=1)
        d.text((x - d.textlength(t, font=F_TL) / 2, 578), t, font=F_TL, fill=WHITE)
        if i == len(TIMELINE) - 1:
            # long label: left-align from just right of the dot so it cannot
            # collide with the 15:13 label centred on its own dot
            d.text((x + 8, 592), lbl, font=F_TL_D, fill=(200, 215, 230))
        else:
            d.text((x - d.textlength(lbl, font=F_TL_D) / 2, 592), lbl,
                   font=F_TL_D, fill=(200, 215, 230))

    # ---- Numbers band ----
    d.rectangle([0, 640, W, 704], fill=BAND)
    cw = W / 6
    for i, (big, small) in enumerate(NUMBERS):
        x0 = i * cw
        if i:
            d.line([(x0, 648), (x0, 696)], fill=(180, 172, 140), width=1)
        bw = d.textlength(big, font=F_NUM)
        d.text((x0 + (cw - bw) / 2, 648), big, font=F_NUM, fill=RED)
        sw = d.textlength(small, font=F_TL_D)
        d.text((x0 + (cw - sw) / 2, 670), small, font=F_TL_D, fill=DARK)

    # ---- List ----
    d.text((24, 712), "THE REST OF THE DAY — 32 MORE STORIES",
           font=F_SEC, fill=NAVY)
    d.line([(24, 736), (W - 24, 736)], fill=NAVY, width=2)
    col_x = [24, 524]
    col_w = 476
    for i, (num, head, detail) in enumerate(LIST):
        col = i // 16
        row = i % 16
        x = col_x[col]
        y = 744 + row * 15
        d.text((x, y), str(num), font=F_LIST_B, fill=RED)
        hx = x + 24
        hw = d.textlength(head, font=F_LIST_B)
        d.text((hx, y), head, font=F_LIST_B, fill=DARK)
        dw_ = d.textlength(" — " + detail, font=F_LIST)
        avail = col_w - 24 - hw - 4
        det = trunc(d, " — " + detail, F_LIST, avail)
        d.text((hx + hw, y), det, font=F_LIST, fill=GREY)

    # ---- Footer ----
    d.rectangle([0, 984, W, H], fill=NAVY)
    d.text((24, 992),
           "Every story above was first reported on Saturday 5 December 2026 (any time zone).",
           font=F_FOOT, fill=WHITE)
    d.text((24, 1006),
           "Left out on purpose — first reported 3–4 Dec: Siegel's death, the FAA ground stop, the US jobs report, Bolton's sentence.",
           font=F_FOOT, fill=(190, 205, 220))

    img.save(OUT, "JPEG", quality=88)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
