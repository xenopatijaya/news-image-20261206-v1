#!/usr/bin/env python3
"""Sunday 6 December 2026 broadsheet renderer ("THE SUNDAY BRIEF").

Design rule for this edition: a story only enters through what
genuinely happens on Sunday 6 December on the Jakarta clock;
Saturday and Friday material keeps its true date in its badge,
its body copy and the DATE CHECK strip at the foot of the page.
Contested tolls and claims carry their source in the same breath.
Everything is drawn with PIL primitives and typeset text, so the
1024x1024 output is byte-stable between runs.
"""
from PIL import Image
from PIL import ImageDraw
from PIL import ImageFont

SIDE = 1024
PAPER = (248, 244, 234)
SHEET = (253, 251, 245)
STRIP = (237, 230, 212)
CHARCOAL = (27, 25, 23)
MUTED = (112, 104, 94)
FRAME = (62, 57, 50)
CRIMSON = (160, 36, 30)
MIDNIGHT = (30, 50, 88)
AMBER = (178, 130, 38)
PINE = (26, 98, 98)
DUSK = (32, 38, 62)
CREAM_TEXT = (250, 232, 172)

FONT_ROOT = "/usr/share/fonts/truetype"
SERIF_HEAVY = FONT_ROOT + "/dejavu/DejaVuSerif-Bold.ttf"
SERIF_PLAIN = FONT_ROOT + "/liberation/LiberationSerif-Regular.ttf"
SANS_PLAIN = FONT_ROOT + "/dejavu/DejaVuSans.ttf"
SANS_HEAVY = FONT_ROOT + "/dejavu/DejaVuSans-Bold.ttf"
MONO_PLAIN = FONT_ROOT + "/dejavu/DejaVuSansMono.ttf"


def font_at(path, points):
    return ImageFont.truetype(path, points)


def wrap_to(canvas, words, font, limit):
    rows = []
    current = ""
    for token in words.split():
        joined = token if current == "" else current + " " + token
        if canvas.textlength(joined, font=font) <= limit or current == "":
            current = joined
        else:
            rows.append(current)
            current = token
    if current != "":
        rows.append(current)
    return rows


def write_block(canvas, left, top, words, font, limit, leading, colour=CHARCOAL, max_rows=None):
    rows = wrap_to(canvas, words, font, limit)
    if max_rows is not None and len(rows) > max_rows:
        raise ValueError("block overflow: %r" % words[:40])
    cursor = top
    for row in rows:
        canvas.text((left, cursor), row, font=font, fill=colour)
        cursor += leading
    return cursor


def tag_chip(canvas, left, top, words, colour):
    font = font_at(SANS_HEAVY, 9)
    span = canvas.textlength(words, font=font) + 11
    canvas.rounded_rectangle([left, top, left + span, top + 15], 7, fill=colour)
    canvas.text((left + 5, top + 2), words, font=font, fill=(255, 255, 255))
    return span


def scene_hood(canvas, left, top, width, height):
    canvas.rectangle([left, top, left + width, top + height], fill=(52, 48, 44))
    canvas.rectangle([left, top + height - 14, left + width, top + height], fill=(96, 86, 72))
    seat_x = left + 66
    canvas.rectangle([seat_x - 13, top + 16, seat_x + 13, top + 58], fill=(122, 44, 40))
    canvas.rectangle([seat_x - 13, top + 16, seat_x + 13, top + 24], fill=(96, 34, 32))
    canvas.rectangle([seat_x - 16, top + 58, seat_x + 16, top + 64], fill=(80, 74, 66))
    canvas.line([seat_x - 12, top + 64, seat_x - 14, top + height - 14], fill=(60, 56, 50), width=3)
    canvas.line([seat_x + 12, top + 64, seat_x + 14, top + height - 14], fill=(60, 56, 50), width=3)
    canvas.line([seat_x - 13, top + 34, seat_x + 13, top + 34], fill=(70, 60, 52), width=2)
    canvas.ellipse([seat_x - 5, top + 40, seat_x + 5, top + 50], outline=(240, 210, 90), width=2)
    canvas.ellipse([seat_x - 1, top + 44, seat_x + 1, top + 46], fill=(240, 210, 90))
    for slot in range(14):
        px = left + 128 + slot * 11
        canvas.ellipse([px, top + 40, px + 7, top + 47], fill=(214, 204, 182))
        canvas.rectangle([px + 1, top + 47, px + 6, top + 66], fill=(88, 94, 74))
        barrel = AMBER if slot < 4 else (150, 144, 130)
        canvas.line([px + 3, top + 52, px - 4, top + 46], fill=barrel, width=2)
    canvas.text((left + 128, top + 70), "4 LIVE · 9 BLANK · 1 IN CHARGE", font=font_at(MONO_PLAIN, 9), fill=(232, 224, 200))
    canvas.ellipse([left + width - 58, top + 8, left + width - 14, top + 52], fill=(250, 240, 200), outline=(150, 130, 92))
    canvas.line([left + width - 36, top + 30, left + width - 36, top + 17], fill=CHARCOAL, width=2)
    canvas.line([left + width - 36, top + 30, left + width - 27, top + 36], fill=CHARCOAL, width=2)
    canvas.text((left + width - 62, top + 56), "02:17 WIB", font=font_at(MONO_PLAIN, 10), fill=(250, 240, 200))


def scene_ukraine(canvas, left, top, width, height):
    canvas.rectangle([left, top, left + width, top + height], fill=DUSK)
    canvas.rectangle([left + 150, top + 30, left + 168, top + height], fill=(120, 126, 140))
    canvas.rectangle([left + 168, top + 44, left + width, top + height], fill=(44, 74, 110))
    for ripple in range(4):
        canvas.line([left + 176, top + 54 + ripple * 9, left + 210, top + 54 + ripple * 9], fill=(140, 180, 210), width=1)
    canvas.line([left + 140, top + 30, left + 178, top + 30], fill=(230, 120, 100), width=3)
    blocks = [(10, 30, 48), (46, 24, 34), (76, 32, 56), (114, 26, 40)]
    for index, (offset, bw, bh) in enumerate(blocks):
        roof = top + height - bh
        canvas.rectangle([left + offset, roof, left + offset + bw, top + height], fill=(58, 64, 88))
        for storey in range(3):
            for bay in range(2):
                glowing = (index * 7 + storey * 3 + bay) in (3, 10, 16)
                shade = (246, 206, 110) if glowing else (36, 40, 58)
                canvas.rectangle([left + offset + 5 + bay * 11, roof + 7 + storey * 13, left + offset + 11 + bay * 11, roof + 13 + storey * 13], fill=shade)
    tree_x = left + 232
    canvas.polygon([(tree_x, top + 14), (tree_x + 22, top + 52), (tree_x - 22, top + 52)], fill=(44, 110, 72))
    canvas.polygon([(tree_x, top + 26), (tree_x + 16, top + 58), (tree_x - 16, top + 58)], fill=(54, 128, 84))
    canvas.ellipse([tree_x - 3, top + 8, tree_x + 3, top + 14], fill=(250, 220, 120))
    canvas.rectangle([tree_x - 3, top + 58, tree_x + 3, top + 70], fill=(110, 80, 50))
    canvas.line([left + 262, top + 10, left + 240, top + 30], fill=(240, 120, 90), width=2)
    canvas.text((left + 8, top + 6), "QUEUES 1-3 · ALL SUNDAY", font=font_at(MONO_PLAIN, 9), fill=(200, 214, 235))


def scene_bitcoin(canvas, left, top, width, height):
    canvas.rectangle([left, top, left + width, top + height], fill=(22, 26, 40))
    descent = [(10, 16), (52, 22), (94, 20), (136, 34), (178, 48), (220, 62), (262, 58), (290, 66)]
    canvas.line([(left + px, top + py) for px, py in descent], fill=(242, 172, 60), width=3)
    for px, py in descent:
        canvas.ellipse([left + px - 3, top + py - 3, left + px + 3, top + py + 3], fill=(252, 214, 126))
    canvas.line([left + 6, top + 74, left + width - 6, top + 74], fill=(214, 92, 80), width=1)
    canvas.text((left + 8, top + 64), "$40k", font=font_at(MONO_PLAIN, 10), fill=(244, 160, 148))
    canvas.text((left + 8, top + 6), "$60,474", font=font_at(MONO_PLAIN, 9), fill=(180, 196, 220))
    canvas.ellipse([left + width - 54, top + 6, left + width - 12, top + 48], fill=(242, 172, 60))
    canvas.text((left + width - 41, top + 15), "B", font=font_at(SERIF_HEAVY, 25), fill=(22, 26, 40))
    for bar in range(5):
        canvas.rectangle([left + 16 + bar * 30, top + height - 7 - (bar * 4) % 11, left + 30 + bar * 30, top + height - 5], fill=(74, 94, 134))


def card_mark(canvas, kind, cx, cy, radius, colour):
    canvas.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=colour)
    white = (252, 250, 244)
    if kind == "mine":
        canvas.polygon([(cx - 7, cy + 6), (cx, cy - 7), (cx + 7, cy + 6)], fill=white)
        canvas.rectangle([cx - 2, cy, cx + 2, cy + 6], fill=colour)
    elif kind == "marble":
        canvas.ellipse([cx - 4, cy - 8, cx + 4, cy], fill=white)
        canvas.polygon([(cx - 7, cy + 2), (cx + 7, cy + 2), (cx + 5, cy + 8), (cx - 5, cy + 8)], fill=(70, 70, 70))
    elif kind == "missile":
        canvas.line([cx - 7, cy + 7, cx + 5, cy - 5], fill=white, width=3)
        canvas.polygon([(cx + 5, cy - 5), (cx + 8, cy - 8), (cx + 8, cy - 1)], fill=(250, 204, 96))
    elif kind == "eye":
        canvas.ellipse([cx - 8, cy - 5, cx + 8, cy + 5], fill=white)
        canvas.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=colour)
    elif kind == "rain":
        canvas.ellipse([cx - 8, cy - 7, cx + 8, cy], fill=white)
        for shift in (-5, 0, 5):
            canvas.line([cx + shift, cy + 2, cx + shift - 2, cy + 8], fill=(176, 220, 252), width=2)
    elif kind == "jet":
        canvas.polygon([(cx - 8, cy + 3), (cx + 8, cy - 3), (cx - 1, cy)], fill=white)
        canvas.polygon([(cx - 1, cy), (cx + 3, cy), (cx, cy + 8)], fill=(224, 224, 224))
    elif kind == "chip":
        canvas.rectangle([cx - 5, cy - 5, cx + 5, cy + 5], fill=white)
        canvas.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], fill=colour)
        for shift in (-4, 0, 4):
            canvas.line([cx + shift, cy - 8, cx + shift, cy - 5], fill=white, width=1)
    elif kind == "scale":
        canvas.line([cx, cy - 7, cx, cy + 6], fill=white, width=2)
        canvas.line([cx - 7, cy - 4, cx + 7, cy - 4], fill=white, width=2)
        canvas.polygon([(cx - 9, cy + 3), (cx - 3, cy + 3), (cx - 6, cy - 4)], fill=(250, 204, 96))
        canvas.polygon([(cx + 3, cy + 3), (cx + 9, cy + 3), (cx + 6, cy - 4)], fill=(250, 204, 96))
    elif kind == "clock":
        canvas.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], outline=white, width=2)
        canvas.line([cx, cy, cx, cy - 5], fill=white, width=2)
        canvas.line([cx, cy, cx + 4, cy + 1], fill=white, width=2)
    elif kind == "chess":
        canvas.rectangle([cx - 3, cy - 7, cx + 3, cy + 1], fill=white)
        canvas.rectangle([cx - 6, cy + 2, cx + 6, cy + 7], fill=white)
        canvas.ellipse([cx - 3, cy - 9, cx + 3, cy - 4], fill=white)
    elif kind == "ballot":
        canvas.rectangle([cx - 7, cy - 1, cx + 7, cy + 8], fill=white)
        canvas.rectangle([cx - 5, cy - 8, cx + 5, cy - 1], fill=(250, 204, 96))
        canvas.line([cx - 3, cy - 4, cx + 3, cy - 4], fill=colour, width=1)
    elif kind == "trophy":
        canvas.polygon([(cx - 6, cy - 7), (cx + 6, cy - 7), (cx + 4, cy + 2), (cx - 4, cy + 2)], fill=(250, 204, 96))
        canvas.rectangle([cx - 2, cy + 2, cx + 2, cy + 6], fill=white)
        canvas.rectangle([cx - 5, cy + 6, cx + 5, cy + 8], fill=white)


LEADS = [
    {
        "head": "17 YEARS END AT 02:17",
        "scene": scene_hood,
        "tag": "SUN 02:17 WIB",
        "tone": CRIMSON,
        "body": ("Shots at 13:14 CST Sat; Nidal Hasan pronounced dead 13:17 \u2014 02:17 Sun in "
                 "Jakarta. Fourteen soldiers: 4 live, 9 blank, 1 in charge; ~55 witnesses. First "
                 "US military execution since 1961, first firing squad since 1945. Sunday: families "
                 "speak; Trump calls it an \u201cact of justice\u201d."),
        "src": "Army · AP · WSJ",
    },
    {
        "head": "UKRAINE WAKES IN THE DARK",
        "scene": scene_ukraine,
        "tag": "SUN · BLACKOUTS",
        "tone": MIDNIGHT,
        "body": ("Saturday's strikes killed at least 12 (Reuters): Kyiv 2 dead, 17 injured; "
                 "Zaporizhzhia 4; Balabyne 2. Kyiv said 25 cruise missiles were downed as 123 drones "
                 "came; Kaniv dam targeted, road closed. Sunday: outage queues 1\u20133 round the clock "
                 "in most regions (Ukrenergo)."),
        "src": "Reuters · Ukrenergo · National Police",
    },
    {
        "head": "$40K IS THE SUNDAY TEST",
        "scene": scene_bitcoin,
        "tag": "SUN 00:01Z",
        "tone": AMBER,
        "body": ("Bitcoin: $43,115 at 00:01Z Sunday (Binance via Finnhub); Saturday low $40,703 "
                 "(Kraken). Week $60,474 \u2192 $43,176, \u221228.6%; crypto cap $1.65tn, \u221221.9%. Dormant "
                 "wallets moved ~28,000 BTC Thu\u2013Sat (Kairos for Bloomberg). Sunday's close decides."),
        "src": "Finnhub · Kraken · Bloomberg",
    },
]

CARDS = [
    {"head": "REKO DIQ: EIGHT EXECUTED", "mark": "mine", "tone": MIDNIGHT, "tag": "SAT\u2192SUN",
     "body": "The siege ends: 8 hostages killed \u2014 1 Australian, 2 South Africans, 5 Pakistanis incl. a serviceman; 7 militants killed, 14 wounded. Barrick's mine stayed shut Sunday. BLF claimed it; Bugti blamed Fitna al Hindustan.",
     "src": "CNN · Barrick"},
    {"head": "GAMBIA COUNTS ITS MARBLES", "mark": "marble", "tone": PINE, "tag": "SUN COUNT",
     "body": "Voting ended Sat 17:00 GMT; Sunday is counting, final due Sunday night. 1,146,474 registered, 7 candidates, one round. November's poll (Barrow 37.9%, Darboe 24.2%) is a poll, not a result.",
     "src": "Reuters · AP"},
    {"head": "RIYADH THREAT INTO SUNDAY", "mark": "missile", "tone": CRIMSON, "tag": "SUN THREAT",
     "body": "Sat: Farasan pier hit, limited damage, no casualties; Riyadh missile and drones intercepted. Coalition \u201cdecisive response\u201d struck a Sanaa fuel depot (Al Masirah). Houthis threaten Faisaliah Tower, Aramco.",
     "src": "Reuters · Coalition"},
    {"head": "600,000: MI6 COUNTS DEAD", "mark": "eye", "tone": MIDNIGHT, "tag": "SAT\u2192SUN",
     "body": "MI6 chief Metreweli, Doha Sat: 600,000+ Russian troops killed, 1.6m+ casualties, ~50,000 killed/wounded a month \u2014 100,000 above September's UK estimate. Russia took just over 0.3% of Ukraine this year.",
     "src": "CNN · AP"},
    {"head": "GAZA: 103,630 TENTS FLOODED", "mark": "rain", "tone": PINE, "tag": "SUN",
     "body": "Media office Sat: 103,630 tents flooded in 3 waves since Nov 7 (70,000 + 22,500 + 11,130 Fri\u2013Sat); 36,816 families, 220,000+ people. WHO Fri: 570 meningitis cases since mid-Oct, 4\u00d7 last year. More rain due Sunday.",
     "src": "Gaza MO · WHO"},
    {"head": "WHOSE MISSILE DOWNED F-16?", "mark": "jet", "tone": MIDNIGHT, "tag": "SUN INQUIRY",
     "body": "Fri: F-16 pilot ejected off Oman; Corsair drone boat rescue, \u201cgood condition\u201d (CENTCOM). Sat dispute: a US official told CBS a SAM likely did it; Iran claimed US friendly fire. The IRGC boat claim is unverified (ISW).",
     "src": "CENTCOM · CBS · ISW"},
    {"head": "NVIDIA: 3 DAYS TO FILE", "mark": "chip", "tone": AMBER, "tag": "SUN CLOCK",
     "body": "Fri NT 10-Q: \u201cmaterial weaknesses\u201d; prior control verdicts \u201cshould no longer be relied upon\u201d \u2014 statements not misstated, Nvidia said. Shares \u22127.81% Fri to $138.81. Extension ends Wed Dec 9.",
     "src": "WSJ · SEC filing"},
    {"head": "SHUTDOWN: TEXT DUE", "mark": "scale", "tone": MIDNIGHT, "tag": "SUN TALKS",
     "body": "Funding runs out Fri Dec 11. Thune hoped for a deal \u201cover the weekend\u201d; text due before Monday. Democrats would bar offensive Iran funding incl. the blockade. Republicans need their votes: 60 required, they hold 53.",
     "src": "AP · NBC"},
    {"head": "SUNDAY DOESN'T COUNT", "mark": "clock", "tone": CRIMSON, "tag": "SUN · EPSTEIN",
     "body": "Epstein Act II: House 419\u20134 Tue, Senate unanimous Wed. Massie: presented Fri; Trump: \u201cnot sent to me yet\u201d. Ten days, Sundays excepted, ends Wed Dec 16 \u2014 today pauses the clock. Pocket-veto risk if House adjourns.",
     "src": "Reuters · Massie"},
    {"head": "GAME 10: GUKESH MUST CHASE", "mark": "chess", "tone": MIDNIGHT, "tag": "SUN 14:00Z",
     "body": "Geneva today 15:00 CET: Gukesh (White) trails Sindarov 3\u00bd\u20135\u00bd. Sindarov needs 2 points from 5 games; Gukesh needs 2 wins just to level. Game 9 Fri drew in 41 moves; Sindarov missed a win. $2.5m fund, first to 7.5.",
     "src": "FIDE · Chess.com"},
    {"head": "LADAKH COUNTS TODAY", "mark": "ballot", "tone": PINE, "tag": "SUN COUNT",
     "body": "Counting Sunday: 100 hill-council seats (95 polled Fri, 2 unopposed, 3 with no candidate) plus panchayat and municipal votes cast Nov 21. Friday turnout 71.85% \u2014 130,930 of 182,216. Sankoo 82.13%, Leh 59.24%.",
     "src": "Ladakh EC · DIPR"},
    {"head": "INDIA'S SUNDAY FINALS", "mark": "trophy", "tone": AMBER, "tag": "SUN",
     "body": "Modi closes the 3-day DGP-IGP meet in Tirupati (700+ officers), then Madurai 16:45 IST. SMAT final 16:30 IST, Nagpur: Baroda's 6th final vs Andhra's 1st. SpiceJet Day 2 grounded; charters only.",
     "src": "PMO · IANS · DGCA"},
]

BRIEFS = [
    ("SUN", "St Nicholas Day; 2nd Advent"),
    ("SUN", "Doha Day 2: Yemen panel 15:30 WIB"),
    ("SAT", "Guterres Hormuz formula stands"),
    ("SAT", "Paparo: China Oct test \u201cbrazen\u201d"),
    ("FRI", "TSMC: $365bn claim vs $265bn"),
    ("FRI", "Waltz picked; starts Jan 1"),
    ("FRI", "Trump: $1.5tn defence ask"),
    ("FRI", "Jobs \u22126k; Fed hike priced 94.6%"),
    ("SAT", "Fujian toll settles at 26"),
    ("FRI", "Tunisia boat: 23+ dead"),
    ("FRI", "Papua toll 62; 11,111 fled"),
    ("THU", "El Ni\u00f1o strongest since 1950 (WMO)"),
    ("WED", "Henna: India joins UNESCO list"),
    ("FRI", "Paris fleet talks: no new list"),
    ("FRI", "Abby Choi: 3 life terms"),
    ("FRI", "Kuno cubs: India at 66 (PIB)"),
    ("THU", "Sarov: 5 dead, radiation normal"),
    ("SAT", "Kaniv dam road closed"),
    ("SUN", "Gambia final due tonight"),
    ("SUN", "BTC weekly close vs $40k"),
]

REDATED = [
    "Fort Hood: shot Sat 13:14 CST",
    "Fujian fire: Fri 23:50; toll Sat",
    "Reko Diq attack: Fri night\u2013Sat",
    "Gambia vote: Sat; Sun = counting",
    "Barrow 37.9%: Nov poll, not result",
    "Henna listing: Wed Dec 3, Xiamen",
    "TSMC $365bn: Fri claim; official $265bn",
    "Waltz pick: Fri night; starts Jan 1",
    "Reagan keynote: Fri; forum Sat",
    "Papua violence: Tue\u2013Wed Dec 1\u20132",
    "Sarov blast: Thu Dec 3 evening",
    "China space test: late Oct, reported Fri",
]

PINS = [
    ("FORT HOOD", 64, 52, 6, -4), ("GENEVA", 232, 32, 6, -4),
    ("KYIV", 284, 28, 6, -4), ("KANIV", 298, 44, 6, -4),
    ("ZAPORIZHZHIA", 314, 54, -30, 5), ("TUNISIA", 216, 64, -46, -4),
    ("GAZA", 288, 78, -34, -4), ("DOHA", 344, 82, 6, 3),
    ("FARASAN", 318, 98, 6, -4), ("HORMUZ", 370, 66, 6, -4),
    ("REKO DIQ", 392, 52, -54, -13), ("LADAKH", 422, 34, 6, -4),
    ("NAGPUR", 410, 90, 6, -4), ("FUJIAN", 454, 64, 6, -4),
    ("GAMBIA", 196, 90, 6, -4), ("PAPUA", 476, 104, -36, -4),
]

CLOCK_LINE = ("SUNDAY WIB \u2014 02:17 Fort Hood \u00b7 07:01 BTC $43,115 \u00b7 15:30 Doha panel "
              "\u00b7 18:00 SMAT final \u00b7 18:15 Madurai \u00b7 21:00 Chess G10 \u00b7 Night: Gambia final")


def render():
    page = Image.new("RGB", (SIDE, SIDE), PAPER)
    canvas = ImageDraw.Draw(page)
    canvas.rectangle([10, 10, SIDE - 11, SIDE - 11], outline=FRAME, width=2)
    canvas.rectangle([16, 16, SIDE - 17, SIDE - 17], outline=FRAME, width=1)

    canvas.text((SIDE // 2, 28), "THE SUNDAY BRIEF", font=font_at(SERIF_HEAVY, 64), fill=CHARCOAL, anchor="ma")
    tag_chip(canvas, SIDE - 210, 34, "EARLY EDITION", CRIMSON)
    canvas.text((SIDE // 2, 100),
                "Sunday, 6 December 2026  \u00b7  St Nicholas Day  \u00b7  The world in one day \u2014 dated, sourced, nothing dressed up",
                font=font_at(SERIF_PLAIN, 17), fill=MUTED, anchor="ma")
    canvas.line([28, 126, SIDE - 28, 126], fill=FRAME, width=2)
    canvas.line([28, 131, SIDE - 28, 131], fill=FRAME, width=1)
    canvas.text((SIDE // 2, 140),
                "17 years end at Fort Hood \u00b7 Ukraine wakes in the dark \u00b7 Bitcoin tests $40k \u00b7 Gambia counts its marbles",
                font=font_at(SANS_HEAVY, 15), fill=MIDNIGHT, anchor="ma")

    canvas.rectangle([28, 164, SIDE - 28, 194], fill=MIDNIGHT)
    clock_font = font_at(SANS_HEAVY, 11)
    assert canvas.textlength(CLOCK_LINE, font=clock_font) <= SIDE - 72, "clock line too wide"
    canvas.text((SIDE // 2, 172), CLOCK_LINE, font=clock_font, fill=(245, 240, 226), anchor="ma")
    canvas.rectangle([28, 200, SIDE - 28, 228], fill=STRIP)
    canvas.text((SIDE // 2, 207),
                "35 STORIES   \u00b7   8 REGIONS   \u00b7   30+ NAMED SOURCES   \u00b7   12 STORIES RE-DATED   \u00b7   DISPUTED FIGURES ATTRIBUTED",
                font=font_at(SANS_HEAVY, 12.5), fill=CHARCOAL, anchor="ma")

    lead_top, lead_height, lead_width = 236, 250, 316
    for position, story in enumerate(LEADS):
        left = 28 + position * (lead_width + 10)
        canvas.rectangle([left, lead_top, left + lead_width, lead_top + lead_height], fill=SHEET, outline=FRAME, width=1)
        story["scene"](canvas, left + 6, lead_top + 6, lead_width - 12, 88)
        tag_chip(canvas, left + 8, lead_top + 100, story["tag"], story["tone"])
        head_font = font_at(SERIF_HEAVY, 16)
        assert canvas.textlength(story["head"], font=head_font) <= lead_width - 14, story["head"]
        canvas.text((left + 8, lead_top + 120), story["head"], font=head_font, fill=CHARCOAL)
        write_block(canvas, left + 8, lead_top + 148, story["body"], font_at(SANS_PLAIN, 11.5), lead_width - 16, 14.5, max_rows=6)
        canvas.text((left + 8, lead_top + lead_height - 16), story["src"], font=font_at(MONO_PLAIN, 9), fill=MUTED)

    card_top, card_height, card_width = 490, 98, 240
    for position, story in enumerate(CARDS):
        column, row = position % 4, position // 4
        left = 28 + column * (card_width + 9)
        top = card_top + row * (card_height + 6)
        canvas.rectangle([left, top, left + card_width, top + card_height], fill=SHEET, outline=FRAME, width=1)
        card_mark(canvas, story["mark"], left + 16, top + 16, 11, story["tone"])
        head_font = font_at(SANS_HEAVY, 11)
        assert canvas.textlength(story["head"], font=head_font) <= card_width - 38, story["head"]
        canvas.text((left + 32, top + 8), story["head"], font=head_font, fill=CHARCOAL)
        write_block(canvas, left + 8, top + 27, story["body"], font_at(SANS_PLAIN, 9.5), card_width - 16, 11, max_rows=5)
        canvas.text((left + 8, top + card_height - 14), story["src"], font=font_at(MONO_PLAIN, 8), fill=MUTED)
        chip_font = font_at(SANS_HEAVY, 9)
        tag_chip(canvas, left + card_width - 8 - (canvas.textlength(story["tag"], font=chip_font) + 11), top + card_height - 18, story["tag"], story["tone"])

    band_top = 800
    canvas.rectangle([28, band_top, 512, band_top + 118], fill=(233, 239, 241), outline=FRAME, width=1)
    canvas.text((36, band_top + 5), "WHERE SUNDAY HAPPENS", font=font_at(SANS_HEAVY, 11), fill=MIDNIGHT)
    for grid_x in range(58, 500, 34):
        for grid_y in range(band_top + 24, band_top + 116, 13):
            canvas.point((grid_x, grid_y), fill=(182, 192, 198))
    for label, px, py, dx, dy in PINS:
        canvas.ellipse([px - 3, band_top + py - 3, px + 3, band_top + py + 3], fill=CRIMSON)
        canvas.text((px + dx, band_top + py + dy), label, font=font_at(SANS_HEAVY, 7.5), fill=CHARCOAL)

    canvas.text((524, band_top + 3), "THE DAY IN BRIEF \u2014 EVERY LINE DATED", font=font_at(SANS_HEAVY, 11), fill=MIDNIGHT)
    brief_font, brief_tag_font = font_at(SANS_PLAIN, 8.5), font_at(SANS_HEAVY, 8)
    for position, (tag, words) in enumerate(BRIEFS):
        column, row = position % 2, position // 2
        left = 524 + column * 240
        top = band_top + 19 + row * 10
        canvas.text((left, top), tag, font=brief_tag_font, fill=CRIMSON)
        offset = canvas.textlength(tag + " ", font=brief_tag_font)
        assert canvas.textlength(words, font=brief_font) <= 232 - offset, words
        canvas.text((left + offset, top), words, font=brief_font, fill=CHARCOAL)

    check_top = 924
    canvas.rectangle([28, check_top, SIDE - 28, check_top + 56], fill=(44, 40, 36))
    canvas.text((40, check_top + 4), "DATE CHECK \u2014 NOT SUNDAY NEWS, HOWEVER OFTEN IT IS DRESSED AS SUCH",
                font=font_at(SANS_HEAVY, 13), fill=CREAM_TEXT)
    check_font = font_at(SANS_PLAIN, 8)
    for position, item in enumerate(REDATED):
        column, row = position % 4, position // 4
        left = 40 + column * 240
        top = check_top + 23 + row * 11
        assert canvas.textlength("\u2715 " + item, font=check_font) <= 234, item
        canvas.text((left, top), "\u2715 " + item, font=check_font, fill=(245, 240, 230))

    canvas.text((SIDE // 2, 988),
                "Method: every story framed by its genuine 6 December development \u00b7 Saturday labelled Saturday \u00b7 compiled Sunday morning WIB",
                font=font_at(SANS_PLAIN, 9.5), fill=MUTED, anchor="ma")

    page = page.quantize(colors=96, method=Image.MEDIANCUT)
    page.save("entry.png", optimize=True)
    print("written entry.png")


if __name__ == "__main__":
    render()
