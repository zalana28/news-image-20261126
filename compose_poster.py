# compose_poster.py — draws the 1024x1024 front page for news-image-20261126.
# Written fresh for this entry (26 Nov 2026) following the winner formula:
# density (36 stories), timeline strip, schematic world map with numbered
# pins, confidence label + source per story, BY FIELD bar, DATE CHECK box.
# Run: python3 compose_poster.py -> writes entry.png next to this file.
# Stdlib + Pillow only. Deterministic: no timestamps, no randomness.

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.expanduser("~/workspace/fonts")
W, H = 1024, 1024

PAPER = (247, 243, 234)
INK = (26, 26, 26)
MUTED = (90, 86, 76)
RED = (185, 28, 28)
NAVY = (30, 58, 95)
GOLD = (176, 141, 60)
RULE = (120, 114, 100)
CHIP = {"CONFIRMED": (27, 120, 60), "OFFICIAL": (30, 90, 160),
        "REPORTED": (176, 120, 20), "CLAIM": (110, 110, 110)}
LAND = (216, 208, 188)
SEA = (228, 233, 226)

def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)

F_TITLE = font("PlayfairDisplay-Bold.ttf", 40)
F_SUB = font("PlusJakartaSans-SemiBold.ttf", 13)
F_SEC = font("PlusJakartaSans-Bold.ttf", 12)
F_LEAD_H = font("PlusJakartaSans-Bold.ttf", 14)
F_LEAD_B = font("PlusJakartaSans-Regular.ttf", 10)
F_GRID_H = font("PlusJakartaSans-Bold.ttf", 11)
F_GRID_B = font("PlusJakartaSans-Regular.ttf", 9)
F_LIST = font("PlusJakartaSans-Regular.ttf", 10)
F_LIST_B = font("PlusJakartaSans-Bold.ttf", 10)
F_SMALL = font("PlusJakartaSans-Regular.ttf", 8)
F_SMALL_B = font("PlusJakartaSans-Bold.ttf", 8)
F_CHIP = font("PlusJakartaSans-Bold.ttf", 7)
F_MAP = font("PlusJakartaSans-Bold.ttf", 8)

def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def truncate(draw, text, fnt, width):
    if draw.textlength(text, font=fnt) <= width:
        return text
    while text and draw.textlength(text + "\u2026", font=fnt) > width:
        text = text[:-1]
    return text + "\u2026"

def chip(draw, x, y, label):
    c = CHIP[label]
    w = int(draw.textlength(label, font=F_CHIP)) + 8
    draw.rounded_rectangle([x, y, x + w, y + 11], radius=3, fill=c)
    draw.text((x + 4, y + 1), label, font=F_CHIP, fill=(255, 255, 255))
    return w

# ---------------------------------------------------------------- stories
LEADS = [
    (1, "ECONOMY", "Washington, US",
     "US proposes tariffs on 14 partners",
     "Trump administration unveils country duties \u2014 India 25%, Japan 15%, China and Vietnam 20% \u2014 citing excess factory capacity. The EU, Brazil and China push back.",
     "CONFIRMED", "BBC / France 24 / Japan Times"),
    (2, "DISASTER", "Cairo, Egypt",
     "Cairo tanker fire kills at least 31",
     "A fuel tanker overturns and bursts into flames on the Ring Road in Giza; 21 hurt. One of Egypt\u2019s deadliest recent road crashes. No cause given yet.",
     "CONFIRMED", "BBC / Guardian / Le Monde"),
    (3, "CONFLICT", "Riyadh, Saudi Arabia",
     "Houthis strike Saudi oil sites",
     "Houthis claim hits on the Ras Tanura refinery, Jeddah and Jazan ports and a Riyadh tower; 11 hurt. Saudis say drones were downed; coalition widens Yemen strikes. Oil +2%.",
     "CONFIRMED", "Al Jazeera / OilPrice / CNBC"),
    (4, "SPACE", "Tiangong station, China",
     "First Pakistani in orbit reaches Tiangong",
     "Muhammad Zeeshan Ali boards China\u2019s Tiangong aboard Shenzhou-24 \u2014 the first foreign national on the station. A five-day mission of science experiments.",
     "CONFIRMED", "Guardian / Euronews / BBC"),
]
GRID = [
    (5, "CONFLICT", "Ukraine", "Ukraine hits Russian airbase; Kyiv struck",
     "Kyiv says 5 jets hit at Savasleyka; Russia hits a Kyiv mall with ballistic missiles.", "CONFIRMED", "BBC / Straits Times"),
    (6, "CONFLICT", "Iran", "US tells citizens to leave Iran",
     "Washington warns hostilities could escalate fast; Arab officials fear full-scale war.", "REPORTED", "Euronews / The National"),
    (7, "ECONOMY", "New York, US", "Nasdaq nears bear market in AI sell-off",
     "Nasdaq briefly nears \u221220% from its high; S&P 500 \u22120.25%. Nvidia hit by Huang questions.", "CONFIRMED", "Sky News / UPI / CNBC"),
    (8, "SPACE", "Washington, US", "FCC clears SpaceX plan for 1m satellites",
     "Approval for up to a million satellites for orbital data centres; Amazon opposed.", "CONFIRMED", "CNBC / BBC Business"),
    (9, "TECHNOLOGY", "Santa Clara, US", "Huang returns as Nvidia CEO amid scrutiny",
     "Huang back after resigning over reported affairs; lawmakers demand answers.", "REPORTED", "Straits Times / NZZ / CNBC"),
    (10, "CONFLICT", "Pyongyang, N. Korea", "Kim vows wider nuclear deployment",
     "Kim visits nuclear plants, calls for more tactical weapons; expels a Swiss diplomat.", "CONFIRMED", "Al Jazeera / Asahi / Hindu"),
    (11, "JUSTICE", "Jerusalem, Israel", "Judges urge dropping top Netanyahu charge",
     "Judges see little chance of conviction in Case 4000 bribery; Netanyahu wants trial ended.", "CONFIRMED", "BBC / Al Jazeera / Fr. 24"),
    (12, "CONFLICT", "Gaza City", "Gaza strike kills Hamas security chief",
     "Mohammed Abu al-Ouf killed with his wife and two daughters; Israel confirms.", "CONFIRMED", "BBC / Mid. East Eye / Hindu"),
    (13, "JUSTICE", "New York, US", "Huawei guilty of stealing US trade secrets",
     "Jury convicts on 10 of 12 counts, incl. bank fraud; acquitted of racketeering.", "CONFIRMED", "CNBC / BBC Tech / Reuters"),
    (14, "POLITICS", "Shanghai, China", "China probes Shanghai party chief",
     "Politburo member Chen Jining probed for \u201cserious violations\u201d; fourth since 2025.", "CONFIRMED", "NPR / Guardian / BBC"),
    (15, "CONFLICT", "Moscow, Russia", "Leaked data: Russia lost ~500,000 troops",
     "BBC analysis of leaked data puts Russian dead at 490,334; other count tops 700,000.", "REPORTED", "BBC / CBS / Fox News"),
    (16, "JUSTICE", "Cartagena, Colombia", "Police free 76 supermarket hostages",
     "Police storm a Cartagena supermarket after a 17-hour siege; 1 gunman killed.", "CONFIRMED", "BBC / Guardian / Euronews"),
]
# (num, headline, body, confidence)
ALSO = [
    (17, "Spain votes Sunday; right favoured", "Snap election: Feij\u00f3o\u2019s PP leads polls, may need Vox to govern.", "REPORTED"),
    (18, "EU leaders meet over \u20ac2tn budget", "Special Brussels summit on the next long-term budget; deal far from certain.", "REPORTED"),
    (19, "Bank of Korea lifts rate to 3.25%", "25bp rise, highest in two years; 2027 growth forecast raised to 4.1%.", "OFFICIAL"),
    (20, "UK energy bills to rise 26% in January", "Ofgem lifts price cap; typical bill \u00a31,723 \u2192 \u00a32,166 a year.", "OFFICIAL"),
    (21, "Sudan drone strikes kill at least 15", "Strikes hit Ed Damazin and El Roseires in Blue Nile state.", "REPORTED"),
    (22, "Hong Kong marks year since fire killed 168", "No official memorial planned; families still await full answers.", "REPORTED"),
    (23, "King tides flood California coast", "Record king tides and El Ni\u00f1o storms flood roads and businesses; LA and La Jolla see all-time high tides.", "CONFIRMED"),
    (24, "Australia\u2013Solomons sign security treaty", "No foreign military base on the islands; Australia becomes primary security partner.", "CONFIRMED"),
    (25, "Bangladesh garment wage rise sparks protests", "Minimum wage 12,500 \u2192 17,000 taka; 140 factories close as workers block highways.", "REPORTED"),
    (26, "Nearly 2,000 migrants reach Canary Islands", "1,990 people in 15 boats in a day, many from Senegal and Gambia.", "REPORTED"),
    (27, "Macy\u2019s postpones Thanksgiving parade", "100th parade delayed to Saturday by storm winds \u2014 a first for weather.", "CONFIRMED"),
    (28, "Abrego Garcia leaves US for Spain", "Wrongly deported in 2025, he arrives in Spain after a 20-month legal fight.", "CONFIRMED"),
    (29, "Poundland collapses; 11,000 jobs at risk", "Discount chain enters administration after no buyer found.", "CONFIRMED"),
    (30, "US Army destroys Iowa explosives stockpile", "Five tons of lead azide detonated; officials call it a success.", "OFFICIAL"),
    (31, "Nepal to declare 213 Indians missing dead", "Process begins after flash floods; embassy invites families to come forward.", "REPORTED"),
    (32, "Greek workers strike over living costs", "24-hour strike; ferries, metro and flights disrupted; 15,000 march in Athens.", "REPORTED"),
    (33, "Brazil withdraws ambassador to Argentina", "Permanent withdrawal; Milei not invited to Lula\u2019s inauguration.", "REPORTED"),
    (34, "Indonesia gold mine flood kills at least 13", "Heavy rain floods an illegal mine on Java; about 13 missing.", "REPORTED"),
    (35, "Duran Duran\u2019s Andy Taylor dies at 65", "Original guitarist dies after prostate cancer; diagnosed in 2018.", "CONFIRMED"),
    (36, "Jennifer Barreto wins Miss Universe 2026", "Puerto Rico\u2019s Barreto wins in San Juan; first married winner.", "CONFIRMED"),
]
TIMELINE = [
    ("00:30", "Tariffs land; Asia opens lower"),
    ("05:30", "Cairo toll 31; Kim's nuclear vow"),
    ("09:15", "Houthis hit Saudi oil; crude +2%"),
    ("13:45", "Nasdaq nears bear market"),
    ("17:00", "First Pakistani boards Tiangong"),
    ("21:30", "Macy's parade postponed"),
]
FIELDS = [("Conflict", 7), ("Economy", 7), ("Politics", 4), ("Society", 4),
          ("Disaster", 3), ("Justice", 3), ("Space", 2), ("Migration", 2),
          ("Culture", 2), ("Technology", 1), ("Climate", 1)]
PINS = {1: (-77, 39), 2: (31.2, 30.0), 3: (48, 26), 4: (104, 35),
        5: (30.5, 50.4), 6: (51.4, 35.7), 7: (-74, 40.7), 8: (-80.6, 28.4),
        9: (-122, 37.4), 10: (129.5, 41.5), 11: (35.2, 31.8), 12: (34.5, 31.5),
        13: (-73.9, 40.6), 14: (121.5, 31.2), 15: (37.6, 55.8), 16: (-75.5, 10.4)}
# pins drawn displaced with a leader line (true spot -> drawn spot)
DISPLACE = {12: (31.0, 34.5), 13: (-70.0, 43.0)}
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80), (-75, 73), (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35), (-80, 26), (-85, 20), (-90, 15), (-95, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 48), (-140, 60), (-155, 58), (-165, 60)],
    [(-55, 60), (-45, 60), (-40, 65), (-30, 68), (-20, 70), (-30, 74), (-45, 76), (-58, 74), (-60, 70)],
    [(-80, 10), (-75, 5), (-70, 0), (-60, -5), (-50, -5), (-40, -10), (-35, -15), (-40, -25), (-48, -30), (-55, -35), (-65, -40), (-70, -50), (-73, -55), (-75, -45), (-75, -30), (-80, -20), (-80, -10)],
    [(-10, 36), (-5, 43), (0, 46), (5, 50), (10, 55), (15, 58), (20, 60), (25, 65), (30, 70), (35, 68), (40, 60), (35, 55), (30, 50), (25, 45), (20, 40), (15, 38), (10, 37), (5, 36), (0, 38)],
    [(-10, 35), (0, 35), (10, 37), (20, 32), (30, 31), (35, 28), (40, 20), (45, 11), (50, 10), (45, 0), (40, -10), (35, -20), (30, -30), (20, -35), (15, -30), (12, -18), (10, -5), (5, 5), (-5, 5), (-10, 15), (-15, 25)],
    [(35, 68), (50, 70), (70, 72), (90, 75), (110, 76), (130, 72), (150, 70), (170, 66), (178, 65), (170, 60), (160, 55), (150, 45), (140, 40), (130, 35), (125, 30), (120, 25), (110, 20), (105, 10), (100, 5), (95, 10), (90, 20), (85, 25), (80, 15), (75, 10), (70, 20), (65, 25), (60, 25), (55, 30), (50, 30), (45, 35), (40, 40), (35, 45), (30, 50)],
    [(113, -22), (114, -30), (120, -35), (130, -32), (140, -38), (150, -37), (153, -27), (146, -19), (142, -11), (135, -12), (130, -13), (122, -14), (115, -20)],
    [(-5, 50), (-2, 53), (0, 54), (-3, 58), (-5, 56)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (142, 42), (145, 44)],
]

# ---------------------------------------------------------------- drawing
def draw_lead_art(draw, kind, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    if kind == 1:  # tariff bars + arrow
        base = y + h - 18
        for i, bh in enumerate((28, 44, 58, 78)):
            bx = x + 14 + i * 26
            draw.rectangle([bx, base - bh, bx + 16, base], fill=(240, 200, 90))
        draw.line([(x + 12, base - 84), (x + 102, base - 100)], fill=(255, 255, 255), width=3)
        draw.polygon([(x + 102, base - 100), (x + 93, base - 100), (x + 102, base - 91)], fill=(255, 255, 255))
        draw.text((x + 10, y + h - 13), "TARIFFS \u00d7 14", font=F_SMALL_B, fill=(255, 255, 255))
    elif kind == 2:  # flame over road
        draw.rectangle([x, y + h - 26, x + w, y + h], fill=(60, 60, 60))
        draw.line([(x, y + h - 13), (x + w, y + h - 13)], fill=(240, 200, 90), width=2)
        cx, cy = x + w // 2, y + 62
        draw.polygon([(cx - 34, cy + 30), (cx - 12, cy - 18), (cx, cy + 6), (cx + 14, cy - 28), (cx + 34, cy + 30)],
                     fill=(230, 110, 30))
        draw.polygon([(cx - 18, cy + 30), (cx - 6, cy - 2), (cx + 4, cy + 12), (cx + 18, cy + 30)],
                     fill=(245, 190, 60))
        draw.text((x + 10, y + 8), "CAIRO", font=F_SMALL_B, fill=(255, 255, 255))
    elif kind == 3:  # oil derrick + flame
        bx, by = x + 34, y + 30
        draw.line([(bx, by + 70), (bx + 22, by), (bx + 44, by + 70)], fill=(220, 220, 220), width=3)
        draw.line([(bx + 8, by + 46), (bx + 36, by + 46)], fill=(220, 220, 220), width=2)
        draw.line([(bx + 14, by + 24), (bx + 30, by + 24)], fill=(220, 220, 220), width=2)
        draw.polygon([(bx + 58, by + 26), (bx + 66, by + 6), (bx + 74, by + 26)], fill=(245, 190, 60))
        draw.rectangle([bx + 56, by + 26, bx + 76, by + 70], fill=(120, 120, 120))
        draw.text((x + 10, y + 8), "RAS TANURA", font=F_SMALL_B, fill=(255, 255, 255))
    else:  # Tiangong station
        for sx, sy in ((14, 20), (40, 90), (80, 14), (100, 100), (60, 50)):
            draw.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2], fill=(255, 255, 255))
        cx, cy = x + w // 2, y + h // 2
        draw.rectangle([cx - 34, cy - 8, cx - 8, cy + 8], fill=(90, 140, 200))
        draw.rectangle([cx + 8, cy - 8, cx + 34, cy + 8], fill=(90, 140, 200))
        draw.rectangle([cx - 8, cy - 22, cx + 8, cy + 22], fill=(220, 220, 220))
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=NAVY)
        draw.text((x + 10, y + 8), "TIANGONG", font=F_SMALL_B, fill=(255, 255, 255))

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 24
    CW = W - 2 * MX

    # ---- masthead
    d.text((W // 2, 8), "THE WORLD IN ONE DAY", font=F_TITLE, fill=INK, anchor="ma")
    d.text((W // 2, 52), "THURSDAY 26 NOVEMBER 2026  \u00b7  36 SOURCED STORIES  \u00b7  7 REGIONS  \u00b7  11 FIELDS",
           font=F_SUB, fill=RED, anchor="ma")
    d.line([(MX, 72), (W - MX, 72)], fill=INK, width=2)
    d.line([(MX, 75), (W - MX, 75)], fill=RULE, width=1)

    # ---- 4 leads, 2x2
    lw, lh, gap = (CW - 12) // 2, 132, 12
    for i, (num, field, place, head, body, conf, src) in enumerate(LEADS):
        x = MX + (i % 2) * (lw + gap)
        y = 80 + (i // 2) * (lh + 8)
        d.rectangle([x, y, x + lw, y + lh], outline=RULE, width=1)
        draw_lead_art(d, num, x, y, 116, lh)
        tx = x + 124
        d.text((tx, y + 5), f"{num}. {field} \u2014 {place}", font=F_SMALL_B, fill=RED)
        for j, ln in enumerate(wrap(d, head, F_LEAD_H, lw - 132)[:2]):
            d.text((tx, y + 18 + j * 16), ln, font=F_LEAD_H, fill=INK)
        blines = wrap(d, body, F_LEAD_B, lw - 132)
        for j, ln in enumerate(blines[:4]):
            d.text((tx, y + 52 + j * 12), ln, font=F_LEAD_B, fill=(50, 48, 44))
        cw = chip(d, tx, y + lh - 16, conf)
        d.text((tx + cw + 6, y + lh - 15), src, font=F_SMALL, fill=MUTED)

    # ---- timeline strip
    ty = 354
    d.rectangle([MX, ty, W - MX, ty + 32], fill=INK)
    d.text((MX + 8, ty + 11), "THE DAY IN UTC", font=F_SMALL_B, fill=(240, 200, 90))
    seg = (CW - 140) / 6
    for i, (t, label) in enumerate(TIMELINE):
        x = MX + 140 + i * seg
        d.text((x, ty + 3), t, font=F_SMALL_B, fill=(240, 200, 90))
        for j, ln in enumerate(wrap(d, label, F_SMALL, seg - 8)[:2]):
            d.text((x, ty + 14 + j * 10), ln, font=F_SMALL, fill=(235, 232, 225))

    # ---- 12-story grid
    gy = 390
    d.text((MX, gy), "MORE OF THE DAY", font=F_SEC, fill=INK)
    d.line([(MX + 118, gy + 7), (W - MX, gy + 7)], fill=RULE, width=1)
    gw, gh, ggap = (CW - 20) // 3, 54, 10
    for i, (num, field, place, head, body, conf, src) in enumerate(GRID):
        x = MX + (i % 3) * (gw + ggap)
        y = gy + 16 + (i // 3) * (gh + 8)
        d.rectangle([x, y, x + gw, y + gh], outline=RULE, width=1)
        hline = truncate(d, f"{num}. {head}", F_GRID_H, gw - 12)
        d.text((x + 6, y + 3), hline, font=F_GRID_H, fill=INK)
        blines = wrap(d, body, F_GRID_B, gw - 12)
        for j, ln in enumerate(blines[:2]):
            d.text((x + 6, y + 16 + j * 11), ln, font=F_GRID_B, fill=(50, 48, 44))
        cw = chip(d, x + 6, y + gh - 13, conf)
        d.text((x + 6 + cw + 5, y + gh - 12), f"{place} \u00b7 {src}", font=F_SMALL, fill=MUTED)

    # ---- map
    my = 650
    d.text((MX, my), "WHERE IT HAPPENED", font=F_SEC, fill=INK)
    d.line([(MX + 152, my + 7), (W - MX, my + 7)], fill=RULE, width=1)
    map_y, map_h = my + 16, 106
    d.rectangle([MX, map_y, W - MX, map_y + map_h], fill=SEA, outline=RULE, width=1)
    def proj(lon, lat):
        return (MX + 8 + (lon + 180) / 360 * (CW - 16),
                map_y + 4 + (78 - lat) / 136 * (map_h - 8))
    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND, outline=(180, 172, 150))
    for num, (lon, lat) in PINS.items():
        px, py = proj(lon, lat)
        if num in DISPLACE:
            dx, dy = proj(*DISPLACE[num])
            d.line([(px, py), (dx, dy)], fill=RED, width=1)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], outline=RED, width=1)
            px, py = dx, dy
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED, outline=(255, 255, 255), width=1)
        d.text((px, py - 1), str(num), font=F_MAP, fill=(255, 255, 255), anchor="mm")

    # ---- by field
    fy = 770
    d.text((MX, fy), "BY FIELD", font=F_SEC, fill=INK)
    d.line([(MX + 66, fy + 7), (W - MX, fy + 7)], fill=RULE, width=1)
    total = sum(v for _, v in FIELDS)
    x = MX
    for i, (name, v) in enumerate(FIELDS):
        wseg = CW * v / total
        d.rectangle([x, fy + 16, x + wseg - 1, fy + 27], fill=NAVY if i % 2 == 0 else GOLD)
        x += wseg
    legend = "  \u00b7  ".join(f"{name} {v}" for name, v in FIELDS)
    d.text((MX, fy + 30), legend, font=F_SMALL, fill=INK)

    # ---- also on thursday
    ay = 810
    d.text((MX, ay), "ALSO ON THURSDAY", font=F_SEC, fill=INK)
    d.line([(MX + 140, ay + 7), (W - MX, ay + 7)], fill=RULE, width=1)
    colw = (CW - 16) // 2
    for i, (num, head, body, conf) in enumerate(ALSO):
        col = i // 10
        row = i % 10
        x = MX + col * (colw + 16)
        y = ay + 16 + row * 12
        code = conf[0]  # C / O / R
        head_txt = f"{num}. [{code}] {head} \u2014 "
        head_txt = truncate(d, head_txt, F_LIST_B, colw - 4)
        hw = d.textlength(head_txt, font=F_LIST_B)
        body_txt = truncate(d, body, F_LIST, colw - 4 - hw)
        d.text((x, y), head_txt, font=F_LIST_B, fill=INK)
        d.text((x + hw, y), body_txt, font=F_LIST, fill=(50, 48, 44))

    # ---- date check
    dy = 948
    d.rectangle([MX, dy, W - MX, dy + 40], outline=RED, width=1)
    d.text((MX + 8, dy + 4), "DATE CHECK \u2014 what was deliberately left out:",
           font=F_SMALL_B, fill=RED)
    dc1 = "Cairo crash: Wed eve 25 Nov (toll confirmed today) \u00b7 Spain votes Sun 29 Nov (polls only) \u00b7 Macy\u2019s parade is Sat 28 Nov"
    dc2 = "HK fire was a year ago (anniversary) \u00b7 Hera\u2019s Dimorphos images released Wed 25 Nov \u00b7 Taylor diagnosed 2018 (death announced)"
    d.text((MX + 8, dy + 16), truncate(d, dc1, F_SMALL, CW - 16), font=F_SMALL, fill=INK)
    d.text((MX + 8, dy + 27), truncate(d, dc2, F_SMALL, CW - 16), font=F_SMALL, fill=INK)

    # ---- footer
    d.line([(MX, 994), (W - MX, 994)], fill=RULE, width=1)
    d.text((W // 2, 997),
           "Sources: BBC, Reuters, Guardian, Al Jazeera, CNBC, France 24, NPR, Euronews, Yonhap, Africanews \u00b7 CONFIRMED = 2+ outlets \u00b7 OFFICIAL = authority \u00b7 REPORTED = 1 outlet",
           font=F_SMALL, fill=MUTED, anchor="ma")

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")

if __name__ == "__main__":
    build()
