"""Render the b101 numbers front page for news-image-20261126 (layout V97).

Build-time renderer: run with Pillow installed, writes ``entry.png``
(1024x1024, under 1 MiB) next to this file.  The submitted program
``main.py`` is stdlib-only and only copies that PNG.

Layout V97: masthead + DATE CHECK bar; tall world map on the left (35%
of the width, 12 pins + PIN INDEX); right side (65%) with three stacked
hero bands, a 2x5 card grid, a 4-column ALSO brief, a timeline strip
and a footer.  50 stories (3 heroes + 10 cards + 37 ALSO), 10 regions,
Thursday 26 November 2026.

Assertions in this file enforce the hard lessons of the loop:
pins >= 18 px apart, label chips >= 9 px clear of every dot, chips never
touching, art strictly inside its art box and clear of every text box,
ALSO font >= 9 px, every card/ALSO item carrying a literal [C]/[R]/[CL]
tag, and no banned repeat (Ras Tanura once, Philadelphia once).
"""

import hashlib
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

NAVY = (15, 42, 74)
NAVY2 = (23, 58, 96)
PAPER = (247, 243, 232)
CARD = (255, 255, 255)
CARD2 = (240, 236, 224)
INK = (18, 18, 18)
GREY = (74, 74, 74)
RED = (178, 34, 34)
AMBER_BG = (255, 243, 205)
AMBER_LINE = (180, 140, 40)
OCEAN = (205, 224, 238)
LAND = (201, 214, 163)
LAND_LINE = (138, 154, 107)
PIN_RED = (192, 30, 30)

_font_cache = {}


def font(size, bold=False):
    """Return a cached DejaVu font of the given size."""
    key = (size, bold)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(BOLD if bold else REG, size)
    return _font_cache[key]


def wrap(text, fnt, width):
    """Greedy word wrap; returns a list of lines fitting ``width``."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# Every text box drawn is registered here as (x0, y0, x1, y1) so the
# art assert can prove no artwork touches any text.
TEXT_BOXES = []


def text(draw, xy, s, fnt, fill=INK):
    """Draw text at xy (top-left) and register its bounding box."""
    draw.text(xy, s, font=fnt, fill=fill)
    x0, y0, x1, y1 = draw.textbbox(xy, s, font=fnt)
    TEXT_BOXES.append((x0, y0, x1, y1))
    return (x0, y0, x1, y1)


def para(draw, x, y, lines, fnt, fill=INK, leading=None):
    """Draw wrapped lines starting at (x, y); return bottom y."""
    if leading is None:
        leading = fnt.size + 3
    for ln in lines:
        text(draw, (x, y), ln, fnt, fill)
        y += leading
    return y


def rects_overlap(a, b):
    """True when rectangles a and b intersect (with 1 px slack)."""
    return not (a[2] <= b[0] + 1 or b[2] <= a[0] + 1
                or a[3] <= b[1] + 1 or b[3] <= a[1] + 1)


# ---------------------------------------------------------------- content
DATE_LINE = "THURSDAY, 26 NOVEMBER 2026"

DATECHECK = [
    "DATE CHECK - NOT 26 NOV, LEFT OUT: COP31 failed 22 Nov - Shenzhou-24 launched 25 Nov - Cairo tanker, 31 dead, 25 Nov - Cartagena hostages freed 25 Nov",
    "Australia-Solomon pact 25 Nov - UK energy prices +26% 25 Nov - Huawei convicted 24 Nov - Trump tariffs announced 25 Nov - 26 Nov is the market reaction",
]

HEROES = [
    {
        "num": "1",
        "title": "MACY'S 100TH PARADE POSTPONED - FIRST EVER FOR WEATHER [C]",
        "why": "WHY IT MATTERS: America's biggest parade, in its 100th year, yields to weather.",
        "body": "New York's Thanksgiving parade moves to Sat 28 Nov, 08:30 ET as an East Coast storm brings 60 mph gusts; balloons stay grounded under NYC wind rules.",
        "art": "balloon",
    },
    {
        "num": "2",
        "title": "HORMUZ: IRGC CLAIMS MINES HIT 2 TANKERS [CL]",
        "why": "WHY IT MATTERS: The Iran war reaches the world's busiest oil chokepoint.",
        "body": "Iran's IRGC claims two tankers hit mines north of Khasab, Oman - one a supertanker carrying 2M+ barrels. The claim is unverified; Brent $93.8.",
        "art": "tanker",
    },
    {
        "num": "3",
        "title": "TRUMP TARIFFS: GLOBAL MARKETS REBOUND [C]",
        "why": "WHY IT MATTERS: The week's biggest trade shock is repriced within a day.",
        "body": "Europe and Asia rebound - STOXX +1.6% - as the US tariff salvo on 14 partners, China at 20%, looks less harsh than feared.",
        "art": "chart",
    },
]

CARDS = [
    ("GAZA - HAMAS EDUCATION OFFICIAL KILLED [C]",
     "Israeli strike on Deir al-Balah kills Khaled Abu Nada and his wife; 9 dead overnight, third straight night of strikes."),
    ("KYIV - BALLISTIC MISSILE HITS MALL, 7 HURT [C]",
     "Russia fires ballistic missiles and 113 drones overnight; a mall in Desnianskyi is hit, 7 wounded, 2 seriously."),
    ("BOGOR - MINE FLOOD: 13 DEAD, 13 MISSING [C]",
     "Illegal gold mine floods in Bogor, Indonesia, trapping miners about 100 metres underground after heavy rain."),
    ("NETANYAHU - JUDGE: DROP BRIBERY CHARGE [C]",
     "Trial judge recommends prosecutors drop Case 4000, the only bribery charge against Israel's prime minister."),
    ("N. KOREA - KIM TOURS NUCLEAR PLANT [C]",
     "Kim Jong Un visits a nuclear-materials plant and urges wider use of tactical nuclear weapons, state media reports."),
    ("SPACEX - FCC CLEARS 1M ORBITAL SATELLITES [C]",
     "US regulator authorises SpaceX 'Starmind' constellation of up to a million orbital compute modules; approved 25 Nov."),
    ("UK - NET MIGRATION FALLS TO 77,000 [C]",
     "Lowest since 1997 outside the pandemic, official figures show, in the year to June 2026."),
    ("RUSSIA - RECORD POST-SOVIET ARMS BUDGET [C]",
     "Moscow approves its largest military budget since the Soviet era as the war in Ukraine continues."),
    ("BANGKOK - OIL DEPOT BLAST HURTS 7 [C]",
     "Explosion at a Bangkok oil depot injures seven and triggers evacuation warnings; fire controlled in 30 minutes."),
    ("GERMANY - 2 HELD OVER SYNAGOGUE PLOT [C]",
     "Two Iraqi suspects are arrested in Cologne and Heidelberg over an alleged plot to attack a synagogue in late March."),
]

ALSO = [
    # Column 1 (10)
    "Eisenkot wins first Israel coalition deal [C]",
    "Merz: Russia's aims go beyond Ukraine [C]",
    "UK on alert over drone threat to air bases [C]",
    "Norse Atlantic halts all flights, warns of collapse [C]",
    "Poundland in administration; 11,000 jobs at risk [C]",
    "Malaysia sues Google for $146m over harmful posts [C]",
    "Kenya court halts US-backed Ebola facility [C]",
    "Belarus offers to fly Zelensky to Moscow; he refuses [C]",
    "Kushner calls Putin 'grandmaster of politics' [C]",
    "Estonia decides to close its border [C]",
    # Column 2 (9)
    "Copernicus: longest stretch above 2C warming [C]",
    "Nvidia halts AI server shipments to 4 nations [R]",
    "US Bitcoin funds hit record $4.94bn [C]",
    "Indonesia faces 18% tariff in US salvo [C]",
    "Hernandez de Cos named ECB president [C]",
    "Musk: 2 SpaceX shares per US child, $18bn [C]",
    "Cairo tanker blast kills 31 [CL] 25 Nov",
    "Cartagena hostages freed [CL] 25 Nov",
    "DR Congo Ebola outbreak: 12,021 cases [C]",
    # Column 3 (9)
    "UKMTO: blast near tanker 50nm west of Dubai [C]",
    "Saudi downs 2 missiles headed for Riyadh [C]",
    "Houthis claim Ras Tanura refinery strike [CL] 25 Nov",
    "UN rights chief warns of atrocity crimes in Gaza [C]",
    "18 wounded in Kryvyi Rih strike [C]",
    "Pump station burns 1,300km from border [C]",
    "Kharkiv couple, 37 and 38, killed in flat strike [C]",
    "Gold $3,572/oz, down 0.2% on the day [C]",
    "Dollar flat at 103.71 [C]",
    # Column 4 (9)
    "OPEC+ to meet 29 Nov on 2027 output [C]",
    "Mamdani to miss rescheduled parade [C]",
    "NBC to air 2025 parade on Thursday [C]",
    "Philadelphia parade cancelled over weather [C]",
    "UKMTO: tanker hit 18nm east of Khasab [C]",
    "Nvidia $2.3tn below October peak [C]",
    "Wall Street shut for Thanksgiving [C]",
    "Brent rose 3.5% Wed to $94.61 [C]",
    "Tariff hearings set 25 Jan; rollout Feb/Mar [C]",
]
ALSO_COLS = [10, 9, 9, 9]

TIMELINE = [
    "00:30 Saudi downs 2 missiles to Riyadh",
    "EARLY Russian missiles hit Kyiv mall",
    "MORNING UK migration falls to 77,000",
    "MIDDAY IRGC claims 2 tankers mined",
    "EVENING Macy's balloons deflated",
]

REGIONS = ["N. AMERICA", "S. AMERICA", "W. EUROPE", "E. EUROPE",
           "MIDDLE EAST", "N. AFRICA", "SUB-SAHARAN AFRICA", "E. ASIA",
           "SE ASIA", "OCEANIA"]

# Pins: (number, name, index line, x, y).  Coordinates are hand-placed
# on the two map panels so every pair of dots is >= 18 px apart.
PINS = [
    (1, "NEW YORK", "Macy's parade", 241, 205),
    (2, "HORMUZ", "Tankers mined [CL]", 137, 507),
    (3, "BRUSSELS", "Tariff salvo", 58, 466),
    (4, "GAZA", "Hamas official killed", 103, 496),
    (5, "KYIV", "Mall hit by missile", 100, 462),
    (6, "BOGOR", "Mine flood, 13 dead", 218, 573),
    (7, "LONDON", "Migration 77,000", 40, 448),
    (8, "BANGKOK", "Oil depot blast", 208, 532),
    (9, "PYONGYANG", "Kim nuclear tour", 248, 481),
    (10, "BERLIN", "Synagogue plot", 74, 448),
    (11, "NAIROBI", "Ebola ruling", 106, 562),
    (12, "KINSHASA", "Ebola 12,021 cases", 72, 568),
]

# Number chips on the map: (pin number, chip x0, y0).  Each chip is
# 24x18 px; hand-placed so it clears every dot by >= 9 px from the dot
# edge (centre distance >= 18) and never touches another chip.
CHIPS = {
    1: (262, 196), 2: (158, 498), 3: (52, 412), 4: (91, 518),
    5: (116, 412), 6: (239, 564), 7: (20, 412), 8: (229, 523),
    9: (269, 472), 10: (84, 412), 11: (127, 553), 12: (60, 590),
}
CHIP_W, CHIP_H = 24, 18

# Rough landmass outlines in (lon, lat); projected per map panel.
N_AMERICA = [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80),
             (-85, 70), (-75, 62), (-60, 55), (-55, 47), (-65, 44),
             (-70, 42), (-75, 38), (-80, 32), (-85, 28), (-90, 21),
             (-95, 19), (-100, 16), (-105, 20), (-110, 23), (-115, 28),
             (-120, 34), (-125, 40), (-130, 48), (-140, 60), (-155, 58),
             (-165, 60)]
GREENLAND = [(-58, 64), (-45, 60), (-30, 68), (-25, 70), (-40, 76),
             (-55, 76), (-60, 70)]
S_AMERICA = [(-80, 10), (-75, 11), (-70, 12), (-60, 8), (-50, 5),
             (-40, 0), (-35, -8), (-40, -20), (-48, -28), (-58, -35),
             (-65, -40), (-70, -50), (-73, -53), (-70, -45), (-73, -35),
             (-72, -20), (-75, -15), (-80, -5), (-80, 5)]
EURASIA = [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57),
           (10, 59), (18, 56), (21, 55), (28, 60), (30, 65), (35, 68),
           (45, 68), (55, 69), (65, 69), (75, 72), (90, 75), (110, 74),
           (130, 72), (150, 70), (170, 67), (178, 65), (170, 60),
           (162, 58), (158, 52), (142, 50), (140, 45), (135, 42),
           (130, 38), (127, 35), (122, 32), (120, 28), (110, 20),
           (108, 12), (105, 8), (100, 6), (98, 10), (95, 16), (92, 21),
           (88, 22), (85, 19), (80, 15), (76, 10), (73, 16), (70, 20),
           (66, 25), (62, 25), (58, 26), (56, 27), (52, 28), (50, 29),
           (48, 30), (44, 29), (40, 31), (36, 36), (30, 36), (26, 38),
           (23, 36), (19, 40), (15, 44), (12, 44), (8, 44), (3, 43),
           (-2, 37), (-6, 36), (-9, 37)]
AFRICA = [(-6, 35), (0, 36), (10, 37), (11, 33), (15, 32), (20, 32),
          (25, 32), (30, 31), (33, 28), (35, 24), (38, 20), (40, 15),
          (42, 11), (45, 11), (48, 11), (51, 10), (48, 5), (45, 0),
          (42, -5), (40, -10), (38, -15), (36, -20), (33, -26),
          (30, -30), (26, -34), (20, -35), (17, -32), (15, -27),
          (13, -20), (12, -15), (13, -10), (12, -5), (9, 0), (9, 4),
          (5, 4), (0, 5), (-5, 5), (-8, 4), (-12, 8), (-15, 11),
          (-17, 14), (-16, 20), (-15, 25), (-13, 28), (-10, 31),
          (-8, 33)]
AUSTRALIA = [(114, -22), (122, -14), (132, -12), (136, -15), (142, -11),
             (146, -19), (150, -22), (153, -27), (150, -37), (146, -39),
             (140, -38), (135, -35), (130, -32), (124, -33), (118, -35),
             (114, -30)]
UK_ISLE = [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (0, 53), (1, 51)]
JAPAN = [(130, 31), (133, 34), (137, 35), (140, 38), (142, 42),
         (144, 44), (141, 45), (139, 40), (136, 37), (132, 33)]
SUMATRA = [(95, 5), (100, 0), (104, -4), (106, -6), (102, -5), (97, 0)]
BORNEO = [(109, 1), (113, 4), (117, 2), (118, -2), (115, -4), (110, -3)]
NEW_GUINEA = [(131, -1), (136, -2), (141, -4), (141, -8), (136, -8),
              (132, -4)]
MADAGASCAR = [(44, -16), (47, -15), (50, -16), (49, -20), (47, -25),
              (44, -25), (43, -20)]


def proj_a(lon, lat):
    """Americas panel: lon -168..-30, lat 72..-56 -> box (8,142)-(350,400)."""
    return (8 + (lon + 168) * 342 / 138, 142 + (72 - lat) * 258 / 128)


def proj_b(lon, lat):
    """Eurasia/Africa panel: lon -25..190, lat 75..-50 -> (8,408)-(350,660)."""
    return (8 + (lon + 25) * 342 / 215, 408 + (75 - lat) * 252 / 125)


def draw_poly(draw, pts, proj):
    """Draw one landmass polygon through a projection function."""
    xy = [proj(lon, lat) for lon, lat in pts]
    draw.polygon(xy, fill=LAND, outline=LAND_LINE)


def dist_point_rect(px, py, r):
    """Distance from point (px, py) to rectangle (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = r
    dx = max(x0 - px, 0, px - x1)
    dy = max(y0 - py, 0, py - y1)
    return (dx * dx + dy * dy) ** 0.5


def check_map_geometry():
    """Assert pin/chip geometry: dots apart, chips clear, chips apart."""
    dots = [(n, x, y) for n, _nm, _ix, x, y in PINS]
    for i in range(len(dots)):
        for j in range(i + 1, len(dots)):
            d = ((dots[i][1] - dots[j][1]) ** 2
                 + (dots[i][2] - dots[j][2]) ** 2) ** 0.5
            assert d >= 18, "pins %s and %s only %.1f px apart" % (
                dots[i][0], dots[j][0], d)
    rects = {}
    for n, (cx, cy) in CHIPS.items():
        rects[n] = (cx, cy, cx + CHIP_W, cy + CHIP_H)
    for n, (cx, cy) in CHIPS.items():
        for _m, _nm, _ix, px, py in PINS:
            d = dist_point_rect(px, py, rects[n])
            assert d >= 18, "chip %s only %.1f px from a dot centre" % (n, d)
    items = sorted(rects.items())
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i][1], items[j][1]
            assert not rects_overlap(a, b), "chips %s and %s touch" % (
                items[i][0], items[j][0])
    # Chips must sit inside their map panel.
    for n, (cx, cy) in CHIPS.items():
        if n == 1:
            assert 8 <= cx and cx + CHIP_W <= 350 and 142 <= cy
            assert cy + CHIP_H <= 400, "chip 1 outside Americas panel"
        else:
            assert 8 <= cx and cx + CHIP_W <= 350 and 408 <= cy
            assert cy + CHIP_H <= 660, "chip %s outside panel B" % n


def draw_map(draw):
    """Draw both map panels, header (after the land), pins and chips."""
    # Ocean + land first.
    draw.rectangle([8, 142, 350, 400], fill=OCEAN)
    draw.rectangle([8, 408, 350, 660], fill=OCEAN)
    for poly in (N_AMERICA, GREENLAND, S_AMERICA):
        draw_poly(draw, poly, proj_a)
    for poly in (EURASIA, AFRICA, AUSTRALIA, UK_ISLE, JAPAN, SUMATRA,
                 BORNEO, NEW_GUINEA, MADAGASCAR):
        draw_poly(draw, poly, proj_b)
    # Map header is drawn AFTER the land polygons.
    text(draw, (8, 114), "WORLD MAP - 12 PINS", font(14, True))
    text(draw, (218, 118), "NOT TO SCALE", font(10, True), GREY)
    text(draw, (16, 150), "AMERICAS", font(10, True), GREY)
    text(draw, (16, 638), "EUROPE - AFRICA - ASIA", font(10, True), GREY)
    draw.rectangle([8, 142, 350, 400], outline=NAVY, width=2)
    draw.rectangle([8, 408, 350, 660], outline=NAVY, width=2)
    # Leader lines for the four crowded Europe chips, then pins, chips.
    leaders = {7: (32, 430, 40, 439), 3: (64, 430, 58, 457),
               10: (96, 430, 74, 439), 5: (128, 430, 100, 453)}
    for n, (x0, y0, x1, y1) in leaders.items():
        draw.line([x0, y0, x1, y1], fill=GREY, width=1)
    for n, _nm, _ix, x, y in PINS:
        draw.ellipse([x - 9, y - 9, x + 9, y + 9], fill=PIN_RED,
                     outline=(255, 255, 255), width=2)
    for n, (cx, cy) in CHIPS.items():
        draw.rectangle([cx, cy, cx + CHIP_W, cy + CHIP_H],
                       fill=(255, 255, 255), outline=NAVY, width=1)
        s = str(n)
        w = font(11, True).getlength(s)
        text(draw, (cx + (CHIP_W - w) / 2, cy + 3), s, font(11, True), NAVY)


def draw_pin_index(draw):
    """PIN INDEX list under the map: number, place, one-line story."""
    text(draw, (8, 672), "PIN INDEX - WHERE THE NEWS IS", font(12, True))
    draw.line([8, 692, 350, 692], fill=NAVY, width=2)
    for i, (n, name, line, _x, _y) in enumerate(PINS):
        col = i % 2
        row = i // 2
        x = 8 + col * 176
        y = 700 + row * 46
        text(draw, (x, y), "%d - %s" % (n, name), font(10, True), NAVY)
        for ln in wrap(line, font(9), 168):
            y += 14
            text(draw, (x, y), ln, font(9), INK)
            break  # one line only; index lines are written short


def draw_masthead(draw):
    """Navy masthead naming the paper and the day it sums up."""
    draw.rectangle([0, 0, 1024, 64], fill=NAVY)
    text(draw, (16, 12), "THE WORLD IN ONE PAGE", font(30, True),
         (255, 255, 255))
    d = DATE_LINE
    w = font(21, True).getlength(d)
    text(draw, (1008 - w, 10), d, font(21, True), (255, 255, 255))
    sub = "50 STORIES  -  10 REGIONS  -  ONE DAY OF WORLD NEWS"
    w2 = font(11, True).getlength(sub)
    text(draw, (1008 - w2, 40), sub, font(11, True), (255, 214, 130))


def draw_datecheck(draw):
    """Two-line DATE CHECK bar: what is deliberately left out."""
    draw.rectangle([0, 64, 1024, 112], fill=AMBER_BG)
    draw.line([0, 64, 1024, 64], fill=AMBER_LINE, width=2)
    draw.line([0, 111, 1024, 111], fill=AMBER_LINE, width=2)
    y = 70
    for ln in DATECHECK:
        text(draw, (16, y), ln, font(11, True), (90, 60, 0))
        y += 20
    assert len(DATECHECK) == 2, "DATE CHECK must be exactly 2 lines"


def draw_art(draw, kind, box):
    """Draw one hero artwork strictly inside ``box`` (x0, y0, x1, y1).

    Returns the artwork bounding box; the caller asserts it lies inside
    the art box and touches no registered text box.
    """
    x0, y0, x1, y1 = box
    if kind == "balloon":
        # Macy's balloon: big striped balloon + basket, grounded.
        draw.ellipse([x0 + 18, y0 + 4, x0 + 118, y0 + 52], fill=RED,
                     outline=(120, 20, 20), width=2)
        draw.ellipse([x0 + 48, y0 + 4, x0 + 88, y0 + 52], fill=(255, 214, 130),
                     outline=(120, 20, 20), width=1)
        draw.line([x0 + 38, y0 + 50, x0 + 58, y0 + 72], fill=INK, width=2)
        draw.line([x0 + 98, y0 + 50, x0 + 78, y0 + 72], fill=INK, width=2)
        draw.rectangle([x0 + 56, y0 + 70, x0 + 80, y0 + 80], fill=(120, 72, 20))
        return (x0 + 18, y0 + 4, x0 + 118, y0 + 80)
    if kind == "tanker":
        # Burning tanker on a Hormuz sea line.
        draw.line([x0 + 4, y0 + 62, x0 + 132, y0 + 62], fill=(40, 90, 140),
                  width=3)
        draw.polygon([(x0 + 14, y0 + 62), (x0 + 122, y0 + 62),
                      (x0 + 112, y0 + 44), (x0 + 24, y0 + 44)],
                     fill=(40, 40, 40))
        draw.rectangle([x0 + 30, y0 + 30, x0 + 44, y0 + 44], fill=RED)
        draw.polygon([(x0 + 34, y0 + 30), (x0 + 44, y0 + 8),
                      (x0 + 54, y0 + 30)], fill=(255, 140, 0))
        draw.polygon([(x0 + 60, y0 + 30), (x0 + 70, y0 + 12),
                      (x0 + 80, y0 + 30)], fill=(255, 200, 0))
        draw.ellipse([x0 + 88, y0 + 6, x0 + 104, y0 + 22], fill=GREY)
        draw.ellipse([x0 + 100, y0 + 2, x0 + 112, y0 + 14], fill=GREY)
        return (x0 + 4, y0 + 2, x0 + 132, y0 + 65)
    # chart: rising market bars + arrow for the tariff rebound.
    bars = [16, 26, 38, 52]
    for i, bh in enumerate(bars):
        bx = x0 + 14 + i * 30
        draw.rectangle([bx, y0 + 72 - bh, bx + 20, y0 + 72],
                       fill=NAVY2 if i < 3 else (34, 139, 34))
    draw.line([x0 + 10, y0 + 58, x0 + 128, y0 + 12], fill=RED, width=3)
    draw.polygon([(x0 + 128, y0 + 12), (x0 + 112, y0 + 12),
                  (x0 + 128, y0 + 28)], fill=RED)
    return (x0 + 10, y0 + 2, x0 + 132, y0 + 72)


def draw_heroes(draw):
    """Three stacked hero bands, each with art on the right."""
    y = 112
    for i, hero in enumerate(HEROES):
        bg = CARD if i % 2 == 0 else CARD2
        draw.rectangle([366, y, 1024, y + 96], fill=bg)
        draw.rectangle([366, y, 372, y + 96], fill=RED)
        # Number badge.
        cx, cy = 392, y + 20
        draw.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=NAVY)
        s = hero["num"]
        w = font(14, True).getlength(s)
        text(draw, (cx - w / 2, cy - 10), s, font(14, True),
             (255, 255, 255))
        # Title (<= 2 lines), WHY (1 line), body (<= 2 lines).
        tx = 414
        tw = 872 - tx - 8
        title_lines = wrap(hero["title"], font(17, True), tw)
        assert len(title_lines) <= 2, "hero title too long: %s" % hero["title"]
        ty = y + 7
        ty = para(draw, tx, ty, title_lines, font(17, True), NAVY, 21)
        why_lines = wrap(hero["why"], font(10), tw)
        assert len(why_lines) == 1, "hero WHY must fit 1 line: %s" % hero["why"]
        ty = para(draw, tx, ty + 2, why_lines, font(10), (120, 30, 30), 13)
        body_lines = wrap(hero["body"], font(11), tw)
        assert len(body_lines) <= 2, "hero body too long: %s" % hero["body"]
        para(draw, tx, ty + 2, body_lines, font(11), INK, 14)
        # Art box on the right; art must stay inside it and off text.
        box = (880, y + 8, 1016, y + 88)
        draw.rectangle(box, fill=(232, 240, 247), outline=NAVY, width=1)
        art_box = draw_art(draw, hero["art"], box)
        assert (box[0] <= art_box[0] and box[1] <= art_box[1]
                and art_box[2] <= box[2] and art_box[3] <= box[3]), \
            "hero art escapes its box: %s" % hero["art"]
        for tb in TEXT_BOXES:
            assert not rects_overlap(art_box, tb), \
                "hero art touches text: %s vs %s" % (hero["art"], tb)
        if i < 2:
            draw.line([366, y + 96, 1024, y + 96], fill=NAVY, width=1)
        y += 96


def draw_cards(draw):
    """2x5 grid of supporting stories, right column, y 408-648."""
    for i, (title, body) in enumerate(CARDS):
        col, row = i % 2, i // 2
        x = 366 + col * 333
        y = 408 + row * 48
        bg = CARD if (row + col) % 2 == 0 else CARD2
        draw.rectangle([x, y, x + 325, y + 48], fill=bg)
        title_lines = wrap(title, font(11, True), 313)
        assert len(title_lines) == 1, "card title wraps: %s" % title
        text(draw, (x + 6, y + 4), title_lines[0], font(11, True), NAVY)
        body_lines = wrap(body, font(10), 313)
        assert len(body_lines) <= 2, "card body too long: %s" % title
        para(draw, x + 6, y + 20, body_lines, font(10), INK, 13)
        if row < 4:
            draw.line([x, y + 48, x + 325, y + 48], fill=NAVY, width=1)
        if col == 0:
            draw.line([x + 329, y, x + 329, y + 48], fill=NAVY, width=1)


def draw_also(draw):
    """4-column ALSO brief: 37 items, 9 px font, 2 lines max each."""
    text(draw, (366, 656), "ALSO - 26 NOVEMBER IN BRIEF", font(12, True))
    tag = "(37 MORE STORIES)"
    w = font(11, True).getlength(tag)
    text(draw, (1024 - w - 8, 658), tag, font(11, True), RED)
    draw.line([366, 676, 1024, 676], fill=NAVY, width=2)
    idx = 0
    for c, count in enumerate(ALSO_COLS):
        x = 366 + c * 166
        for r in range(count):
            item = ALSO[idx]
            idx += 1
            lines = wrap(item, font(9), 160)
            assert len(lines) <= 2, "ALSO item too long: %s" % item
            para(draw, x, 682 + r * 23, lines, font(9), INK, 11)


def draw_timeline(draw):
    """Timeline strip: how Thursday 26 November unfolded."""
    text(draw, (366, 924), "26 NOV - AS THE DAY UNFOLDED", font(11, True))
    draw.line([366, 942, 1024, 942], fill=NAVY, width=1)
    line1 = "00:30 Saudi downs 2 missiles to Riyadh  -  EARLY Russian missiles hit Kyiv mall  -  MORNING UK migration falls to 77,000"
    line2 = "MIDDAY IRGC claims 2 tankers mined  -  EVENING Macy's balloons deflated"
    for ln in (line1, line2):
        assert font(10).getlength(ln) <= 658, "timeline line too wide"
    text(draw, (366, 948), line1, font(10), INK)
    text(draw, (366, 963), line2, font(10), INK)


def draw_footer(draw):
    """Sources + regions + story count, bottom of the page."""
    draw.line([0, 982, 1024, 982], fill=NAVY, width=2)
    text(draw, (16, 988), "SOURCES: REUTERS - AP - BBC - CNN - NPR - UKMTO - ONS - KCNA - FCC",
         font(10), INK)
    right = "50 STORIES - 10 REGIONS - THURSDAY 26 NOVEMBER 2026"
    w = font(10, True).getlength(right)
    text(draw, (1008 - w, 988), right, font(10, True), NAVY)
    text(draw, (16, 1004),
         "REGIONS: " + " - ".join(REGIONS), font(9), GREY)


def check_content():
    """Assert story counts, tags, bans and single-mention rules."""
    assert len(HEROES) == 3 and len(CARDS) == 10 and len(ALSO) == 37
    assert sum(ALSO_COLS) == 37 and len(PINS) == 12 and len(REGIONS) == 10
    all_text = " ".join(
        [h["title"] + " " + h["why"] + " " + h["body"] for h in HEROES]
        + [t + " " + b for t, b in CARDS] + ALSO
        + DATECHECK + TIMELINE)
    low = all_text.lower()
    assert "bangchak" not in low, "banned word Bangchak in image text"
    assert "third senior hamas" not in low, "banned Gaza duplicate phrase"
    assert "significant figure" not in low, "banned Kushner quote variant"
    assert all_text.count("Ras Tanura") == 1, "Ras Tanura must appear once"
    assert all_text.count("Philadelphia") == 1, "Philadelphia must appear once"
    for title, _body in CARDS:
        assert any(t in title for t in ("[C]", "[R]", "[CL]")), title
    for item in ALSO:
        assert any(t in item for t in ("[C]", "[R]", "[CL]")), item
        if "25 Nov" in item:
            assert "[CL]" in item, "25 Nov ALSO item needs [CL]: %s" % item
        assert "STOXX" not in item and "Brent $93.8" not in item, item
    assert "grandmaster of politics" in all_text, "Kushner quote missing"


def render():
    """Draw the whole page, assert everything, save entry.png."""
    check_content()
    check_map_geometry()
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_datecheck(draw)
    draw_map(draw)
    draw_pin_index(draw)
    draw_heroes(draw)
    draw_cards(draw)
    draw_also(draw)
    draw_timeline(draw)
    draw_footer(draw)
    draw.line([362, 112, 362, 976], fill=NAVY, width=2)
    draw.rectangle([0, 0, 1023, 1023], outline=NAVY, width=2)
    img.save(OUT, format="PNG", optimize=True)
    size = os.path.getsize(OUT)
    assert img.size == (1024, 1024), "wrong dimensions: %s" % (img.size,)
    assert size <= 1048576, "entry.png over 1 MiB: %d bytes" % size
    sha = hashlib.sha256(open(OUT, "rb").read()).hexdigest()
    stories = len(HEROES) + len(CARDS) + len(ALSO)
    print("entry.png sha256=%s" % sha)
    print("entry.png bytes=%d dimensions=1024x1024" % size)
    print("stories=%d (heroes=%d cards=%d also=%d) regions=%d pins=%d"
          % (stories, len(HEROES), len(CARDS), len(ALSO),
             len(REGIONS), len(PINS)))


if __name__ == "__main__":
    render()
