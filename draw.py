#!/usr/bin/env python3
"""THE SUNDAY BRIEF — early edition for Sunday 6 December 2026.

Date-honest broadsheet: every story enters through what genuinely
happened or lands on Sunday 6 December (WIB clock shown in-image);
Saturday and Friday events keep their true dates in badges, body
text and the DATE CHECK strip. Disputed tolls and claims stay
attributed to their named source. All wording is typeset with PIL
so it renders sharp; the three lead scenes and card glyphs are
flat vector shapes drawn in code. Output is deterministic.
"""
from PIL import Image, ImageDraw, ImageFont

PAGE_W = PAGE_H = 1024
CREAM = (248, 244, 234)
CARD = (253, 251, 245)
BAND = (237, 230, 212)
INK = (27, 25, 23)
FADE = (112, 104, 94)
RULE = (62, 57, 50)
RED = (160, 36, 30)
NAVY = (30, 50, 88)
GOLD = (178, 130, 38)
TEAL = (26, 98, 98)
NIGHT = (32, 38, 62)
PALE = (250, 232, 172)

F_SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
F_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
F_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
F_SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def face(path, size):
    return ImageFont.truetype(path, size)


def fit_lines(dr, text, font, width):
    """Greedy word wrap; returns the list of rendered lines."""
    out, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if dr.textlength(trial, font=font) <= width or not cur:
            cur = trial
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def para(dr, x, y, text, font, width, step, colour=INK, cap=None):
    lines = fit_lines(dr, text, font, width)
    if cap is not None and len(lines) > cap:
        raise ValueError("overflow: %r needs %d lines" % (text[:40], len(lines)))
    for ln in lines:
        dr.text((x, y), ln, font=font, fill=colour)
        y += step
    return y


def pill(dr, x, y, label, colour):
    font = face(F_SANS_B, 9)
    w = dr.textlength(label, font=font) + 11
    dr.rounded_rectangle([x, y, x + w, y + 15], 7, fill=colour)
    dr.text((x + 5, y + 2), label, font=font, fill=(255, 255, 255))
    return w


# ---------------------------------------------------------------- scenes
def art_hood(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(52, 48, 44))
    dr.rectangle([x, y + h - 14, x + w, y + h], fill=(96, 86, 72))
    # execution chair, centre-left: tall back, seat, legs, target mark
    cx = x + 66
    dr.rectangle([cx - 13, y + 16, cx + 13, y + 58], fill=(122, 44, 40))
    dr.rectangle([cx - 13, y + 16, cx + 13, y + 24], fill=(96, 34, 32))
    dr.rectangle([cx - 16, y + 58, cx + 16, y + 64], fill=(80, 74, 66))
    dr.line([cx - 12, y + 64, cx - 14, y + h - 14], fill=(60, 56, 50), width=3)
    dr.line([cx + 12, y + 64, cx + 14, y + h - 14], fill=(60, 56, 50), width=3)
    dr.line([cx - 13, y + 34, cx + 13, y + 34], fill=(70, 60, 52), width=2)
    dr.ellipse([cx - 5, y + 40, cx + 5, y + 50], outline=(240, 210, 90), width=2)
    dr.ellipse([cx - 1, y + 44, cx + 1, y + 46], fill=(240, 210, 90))
    # fourteen-strong detail: four live rounds marked in gold
    for i in range(14):
        px = x + 128 + i * 11
        dr.ellipse([px, y + 40, px + 7, y + 47], fill=(214, 204, 182))
        dr.rectangle([px + 1, y + 47, px + 6, y + 66], fill=(88, 94, 74))
        tick = GOLD if i < 4 else (150, 144, 130)
        dr.line([px + 3, y + 52, px - 4, y + 46], fill=tick, width=2)
    dr.text((x + 128, y + 70), "4 LIVE · 9 BLANK · 1 IN CHARGE", font=face(F_MONO, 9), fill=(232, 224, 200))
    # the Sunday clock
    dr.ellipse([x + w - 58, y + 8, x + w - 14, y + 52], fill=(250, 240, 200), outline=(150, 130, 92))
    dr.line([x + w - 36, y + 30, x + w - 36, y + 17], fill=INK, width=2)
    dr.line([x + w - 36, y + 30, x + w - 27, y + 36], fill=INK, width=2)
    dr.text((x + w - 62, y + 56), "02:17 WIB", font=face(F_MONO, 10), fill=(250, 240, 200))


def art_ukraine(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=NIGHT)
    # Kaniv dam wall and river
    dr.rectangle([x + 150, y + 30, x + 168, y + h], fill=(120, 126, 140))
    dr.rectangle([x + 168, y + 44, x + w, y + h], fill=(44, 74, 110))
    for i in range(4):
        dr.line([x + 176, y + 54 + i * 9, x + 210, y + 54 + i * 9], fill=(140, 180, 210), width=1)
    dr.line([x + 140, y + 30, x + 178, y + 30], fill=(230, 120, 100), width=3)
    # dark homes, three windows still lit
    for i, (bx, bw, bh) in enumerate([(10, 30, 48), (46, 24, 34), (76, 32, 56), (114, 26, 40)]):
        top = y + h - bh
        dr.rectangle([x + bx, top, x + bx + bw, y + h], fill=(58, 64, 88))
        for r in range(3):
            for c in range(2):
                lit = (i * 7 + r * 3 + c) in (3, 10, 16)
                col = (246, 206, 110) if lit else (36, 40, 58)
                dr.rectangle([x + bx + 5 + c * 11, top + 7 + r * 13, x + bx + 11 + c * 11, top + 13 + r * 13], fill=col)
    # Zaporizhzhia Christmas tree
    tx = x + 232
    dr.polygon([(tx, y + 14), (tx + 22, y + 52), (tx - 22, y + 52)], fill=(44, 110, 72))
    dr.polygon([(tx, y + 26), (tx + 16, y + 58), (tx - 16, y + 58)], fill=(54, 128, 84))
    dr.ellipse([tx - 3, y + 8, tx + 3, y + 14], fill=(250, 220, 120))
    dr.rectangle([tx - 3, y + 58, tx + 3, y + 70], fill=(110, 80, 50))
    dr.line([x + 262, y + 10, x + 240, y + 30], fill=(240, 120, 90), width=2)
    dr.text((x + 8, y + 6), "QUEUES 1-3 · ALL SUNDAY", font=face(F_MONO, 9), fill=(200, 214, 235))


def art_bitcoin(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(22, 26, 40))
    path = [(10, 16), (52, 22), (94, 20), (136, 34), (178, 48), (220, 62), (262, 58), (290, 66)]
    dr.line([(x + px, y + py) for px, py in path], fill=(242, 172, 60), width=3)
    for px, py in path:
        dr.ellipse([x + px - 3, y + py - 3, x + px + 3, y + py + 3], fill=(252, 214, 126))
    dr.line([x + 6, y + 74, x + w - 6, y + 74], fill=(214, 92, 80), width=1)
    dr.text((x + 8, y + 64), "$40k", font=face(F_MONO, 10), fill=(244, 160, 148))
    dr.text((x + 8, y + 6), "$60,474", font=face(F_MONO, 9), fill=(180, 196, 220))
    dr.ellipse([x + w - 54, y + 6, x + w - 12, y + 48], fill=(242, 172, 60))
    dr.text((x + w - 41, y + 15), "B", font=face(F_SERIF_B, 25), fill=(22, 26, 40))
    for i in range(5):
        dr.rectangle([x + 16 + i * 30, y + h - 7 - (i * 4) % 11, x + 30 + i * 30, y + h - 5], fill=(74, 94, 134))


def glyph(dr, kind, cx, cy, r, colour):
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=colour)
    white = (252, 250, 244)
    if kind == "mine":
        dr.polygon([(cx - 7, cy + 6), (cx, cy - 7), (cx + 7, cy + 6)], fill=white)
        dr.rectangle([cx - 2, cy, cx + 2, cy + 6], fill=colour)
    elif kind == "marble":
        dr.ellipse([cx - 4, cy - 8, cx + 4, cy], fill=white)
        dr.polygon([(cx - 7, cy + 2), (cx + 7, cy + 2), (cx + 5, cy + 8), (cx - 5, cy + 8)], fill=(70, 70, 70))
    elif kind == "missile":
        dr.line([cx - 7, cy + 7, cx + 5, cy - 5], fill=white, width=3)
        dr.polygon([(cx + 5, cy - 5), (cx + 8, cy - 8), (cx + 8, cy - 1)], fill=(250, 204, 96))
    elif kind == "eye":
        dr.ellipse([cx - 8, cy - 5, cx + 8, cy + 5], fill=white)
        dr.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=colour)
    elif kind == "rain":
        dr.ellipse([cx - 8, cy - 7, cx + 8, cy], fill=white)
        for dx in (-5, 0, 5):
            dr.line([cx + dx, cy + 2, cx + dx - 2, cy + 8], fill=(176, 220, 252), width=2)
    elif kind == "jet":
        dr.polygon([(cx - 8, cy + 3), (cx + 8, cy - 3), (cx - 1, cy)], fill=white)
        dr.polygon([(cx - 1, cy), (cx + 3, cy), (cx, cy + 8)], fill=(224, 224, 224))
    elif kind == "chip":
        dr.rectangle([cx - 5, cy - 5, cx + 5, cy + 5], fill=white)
        dr.rectangle([cx - 2, cy - 2, cx + 2, cy + 2], fill=colour)
        for dx in (-4, 0, 4):
            dr.line([cx + dx, cy - 8, cx + dx, cy - 5], fill=white, width=1)
    elif kind == "scale":
        dr.line([cx, cy - 7, cx, cy + 6], fill=white, width=2)
        dr.line([cx - 7, cy - 4, cx + 7, cy - 4], fill=white, width=2)
        dr.polygon([(cx - 9, cy + 3), (cx - 3, cy + 3), (cx - 6, cy - 4)], fill=(250, 204, 96))
        dr.polygon([(cx + 3, cy + 3), (cx + 9, cy + 3), (cx + 6, cy - 4)], fill=(250, 204, 96))
    elif kind == "clock":
        dr.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], outline=white, width=2)
        dr.line([cx, cy, cx, cy - 5], fill=white, width=2)
        dr.line([cx, cy, cx + 4, cy + 1], fill=white, width=2)
    elif kind == "chess":
        dr.rectangle([cx - 3, cy - 7, cx + 3, cy + 1], fill=white)
        dr.rectangle([cx - 6, cy + 2, cx + 6, cy + 7], fill=white)
        dr.ellipse([cx - 3, cy - 9, cx + 3, cy - 4], fill=white)
    elif kind == "ballot":
        dr.rectangle([cx - 7, cy - 1, cx + 7, cy + 8], fill=white)
        dr.rectangle([cx - 5, cy - 8, cx + 5, cy - 1], fill=(250, 204, 96))
        dr.line([cx - 3, cy - 4, cx + 3, cy - 4], fill=colour, width=1)
    elif kind == "trophy":
        dr.polygon([(cx - 6, cy - 7), (cx + 6, cy - 7), (cx + 4, cy + 2), (cx - 4, cy + 2)], fill=(250, 204, 96))
        dr.rectangle([cx - 2, cy + 2, cx + 2, cy + 6], fill=white)
        dr.rectangle([cx - 5, cy + 6, cx + 5, cy + 8], fill=white)


LEAD_STORIES = [
    ("17 YEARS END AT 02:17", art_hood, "SUN 02:17 WIB", RED,
     "Shots at 13:14 CST Sat; Nidal Hasan pronounced dead 13:17 \u2014 02:17 Sun in "
     "Jakarta. Fourteen soldiers: 4 live, 9 blank, 1 in charge; ~55 witnesses. First "
     "US military execution since 1961, first firing squad since 1945. Sunday: families "
     "speak; Trump calls it an \u201cact of justice\u201d.",
     "Army · AP · WSJ"),
    ("UKRAINE WAKES IN THE DARK", art_ukraine, "SUN · BLACKOUTS", NAVY,
     "Saturday's strikes killed at least 12 (Reuters): Kyiv 2 dead, 17 injured; "
     "Zaporizhzhia 4; Balabyne 2. Kyiv said 25 cruise missiles were downed as 123 drones "
     "came; Kaniv dam targeted, road closed. Sunday: outage queues 1\u20133 round the clock "
     "in most regions (Ukrenergo).",
     "Reuters · Ukrenergo · National Police"),
    ("$40K IS THE SUNDAY TEST", art_bitcoin, "SUN 00:01Z", GOLD,
     "Bitcoin: $43,115 at 00:01Z Sunday (Binance via Finnhub); Saturday low $40,703 "
     "(Kraken). Week $60,474 \u2192 $43,176, \u221228.6%; crypto cap $1.65tn, \u221221.9%. Dormant "
     "wallets moved ~28,000 BTC Thu\u2013Sat (Kairos for Bloomberg). Sunday's close decides.",
     "Finnhub · Kraken · Bloomberg"),
]

CARD_STORIES = [
    ("REKO DIQ: EIGHT EXECUTED", "mine", NAVY, "SAT\u2192SUN",
     "The siege ends: 8 hostages killed \u2014 1 Australian, 2 South Africans, 5 Pakistanis incl. a serviceman; 7 militants killed, 14 wounded. Barrick's mine stayed shut Sunday. BLF claimed it; Bugti blamed Fitna al Hindustan.",
     "CNN · Barrick"),
    ("GAMBIA COUNTS ITS MARBLES", "marble", TEAL, "SUN COUNT",
     "Voting ended Sat 17:00 GMT; Sunday is counting, final due Sunday night. 1,146,474 registered, 7 candidates, one round. November's poll (Barrow 37.9%, Darboe 24.2%) is a poll, not a result.",
     "Reuters · AP"),
    ("RIYADH THREAT INTO SUNDAY", "missile", RED, "SUN THREAT",
     "Sat: Farasan pier hit, limited damage, no casualties; Riyadh missile and drones intercepted. Coalition \u201cdecisive response\u201d struck a Sanaa fuel depot (Al Masirah). Houthis threaten Faisaliah Tower, Aramco.",
     "Reuters · Coalition"),
    ("600,000: MI6 COUNTS DEAD", "eye", NAVY, "SAT\u2192SUN",
     "MI6 chief Metreweli, Doha Sat: 600,000+ Russian troops killed, 1.6m+ casualties, ~50,000 killed/wounded a month \u2014 100,000 above September's UK estimate. Russia took just over 0.3% of Ukraine this year.",
     "CNN · AP"),
    ("GAZA: 103,630 TENTS FLOODED", "rain", TEAL, "SUN",
     "Media office Sat: 103,630 tents flooded in 3 waves since Nov 7 (70,000 + 22,500 + 11,130 Fri\u2013Sat); 36,816 families, 220,000+ people. WHO Fri: 570 meningitis cases since mid-Oct, 4\u00d7 last year. More rain due Sunday.",
     "Gaza MO · WHO"),
    ("WHOSE MISSILE DOWNED F-16?", "jet", NAVY, "SUN INQUIRY",
     "Fri: F-16 pilot ejected off Oman; Corsair drone boat rescue, \u201cgood condition\u201d (CENTCOM). Sat dispute: a US official told CBS a SAM likely did it; Iran claimed US friendly fire. The IRGC boat claim is unverified (ISW).",
     "CENTCOM · CBS · ISW"),
    ("NVIDIA: 3 DAYS TO FILE", "chip", GOLD, "SUN CLOCK",
     "Fri NT 10-Q: \u201cmaterial weaknesses\u201d; prior control verdicts \u201cshould no longer be relied upon\u201d \u2014 statements not misstated, Nvidia said. Shares \u22127.81% Fri to $138.81. Extension ends Wed Dec 9.",
     "WSJ · SEC filing"),
    ("SHUTDOWN: TEXT DUE", "scale", NAVY, "SUN TALKS",
     "Funding runs out Fri Dec 11. Thune hoped for a deal \u201cover the weekend\u201d; text due before Monday. Democrats would bar offensive Iran funding incl. the blockade. Republicans need their votes: 60 required, they hold 53.",
     "AP · NBC"),
    ("SUNDAY DOESN'T COUNT", "clock", RED, "SUN · EPSTEIN",
     "Epstein Act II: House 419\u20134 Tue, Senate unanimous Wed. Massie: presented Fri; Trump: \u201cnot sent to me yet\u201d. Ten days, Sundays excepted, ends Wed Dec 16 \u2014 today pauses the clock. Pocket-veto risk if House adjourns.",
     "Reuters · Massie"),
    ("GAME 10: GUKESH MUST CHASE", "chess", NAVY, "SUN 14:00Z",
     "Geneva today 15:00 CET: Gukesh (White) trails Sindarov 3\u00bd\u20135\u00bd. Sindarov needs 2 points from 5 games; Gukesh needs 2 wins just to level. Game 9 Fri drew in 41 moves; Sindarov missed a win. $2.5m fund, first to 7.5.",
     "FIDE · Chess.com"),
    ("LADAKH COUNTS TODAY", "ballot", TEAL, "SUN COUNT",
     "Counting Sunday: 100 hill-council seats (95 polled Fri, 2 unopposed, 3 with no candidate) plus panchayat and municipal votes cast Nov 21. Friday turnout 71.85% \u2014 130,930 of 182,216. Sankoo 82.13%, Leh 59.24%.",
     "Ladakh EC · DIPR"),
    ("INDIA'S SUNDAY FINALS", "trophy", GOLD, "SUN",
     "Modi closes the 3-day DGP-IGP meet in Tirupati (700+ officers), then Madurai 16:45 IST. SMAT final 16:30 IST, Nagpur: Baroda's 6th final vs Andhra's 1st. SpiceJet Day 2 grounded; charters only.",
     "PMO · IANS · DGCA"),
]

BRIEF_LINES = [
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

MAP_PINS = [
    # name, x, y, label dx, label dy (labels steered clear of neighbours)
    ("FORT HOOD", 64, 52, 6, -4), ("GENEVA", 232, 32, 6, -4),
    ("KYIV", 284, 28, 6, -4), ("KANIV", 298, 44, 6, -4),
    ("ZAPORIZHZHIA", 314, 54, -30, 5), ("TUNISIA", 216, 64, -46, -4),
    ("GAZA", 288, 78, -34, -4), ("DOHA", 344, 82, 6, 3),
    ("FARASAN", 318, 98, 6, -4), ("HORMUZ", 370, 66, 6, -4),
    ("REKO DIQ", 392, 52, -54, -13), ("LADAKH", 422, 34, 6, -4),
    ("NAGPUR", 410, 90, 6, -4), ("FUJIAN", 454, 64, 6, -4),
    ("GAMBIA", 196, 90, 6, -4), ("PAPUA", 476, 104, -36, -4),
]

SUNDAY_CLOCK = ("SUNDAY WIB \u2014 02:17 Fort Hood \u00b7 07:01 BTC $43,115 \u00b7 15:30 Doha panel "
                "\u00b7 18:00 SMAT final \u00b7 18:15 Madurai \u00b7 21:00 Chess G10 \u00b7 Night: Gambia final")


def build():
    img = Image.new("RGB", (PAGE_W, PAGE_H), CREAM)
    dr = ImageDraw.Draw(img)
    dr.rectangle([10, 10, PAGE_W - 11, PAGE_H - 11], outline=RULE, width=2)
    dr.rectangle([16, 16, PAGE_W - 17, PAGE_H - 17], outline=RULE, width=1)

    # masthead
    dr.text((PAGE_W // 2, 28), "THE SUNDAY BRIEF", font=face(F_SERIF_B, 64), fill=INK, anchor="ma")
    pill(dr, PAGE_W - 210, 34, "EARLY EDITION", RED)
    dr.text((PAGE_W // 2, 100),
            "Sunday, 6 December 2026  \u00b7  St Nicholas Day  \u00b7  The world in one day \u2014 dated, sourced, nothing dressed up",
            font=face(F_SERIF, 17), fill=FADE, anchor="ma")
    dr.line([28, 126, PAGE_W - 28, 126], fill=RULE, width=2)
    dr.line([28, 131, PAGE_W - 28, 131], fill=RULE, width=1)
    dr.text((PAGE_W // 2, 140),
            "17 years end at Fort Hood \u00b7 Ukraine wakes in the dark \u00b7 Bitcoin tests $40k \u00b7 Gambia counts its marbles",
            font=face(F_SANS_B, 15), fill=NAVY, anchor="ma")

    # Sunday clock + stat strip
    dr.rectangle([28, 164, PAGE_W - 28, 194], fill=NAVY)
    clock_font = face(F_SANS_B, 11)
    assert dr.textlength(SUNDAY_CLOCK, font=clock_font) <= PAGE_W - 72, "clock line too wide"
    dr.text((PAGE_W // 2, 172), SUNDAY_CLOCK, font=clock_font, fill=(245, 240, 226), anchor="ma")
    dr.rectangle([28, 200, PAGE_W - 28, 228], fill=BAND)
    dr.text((PAGE_W // 2, 207),
            "35 STORIES   \u00b7   8 REGIONS   \u00b7   30+ NAMED SOURCES   \u00b7   12 STORIES RE-DATED   \u00b7   DISPUTED FIGURES ATTRIBUTED",
            font=face(F_SANS_B, 12.5), fill=INK, anchor="ma")

    # three Sunday leads
    lead_y, lead_h, lead_w = 236, 250, 316
    for i, (head, art, tag, colour, body, src) in enumerate(LEAD_STORIES):
        x = 28 + i * (lead_w + 10)
        dr.rectangle([x, lead_y, x + lead_w, lead_y + lead_h], fill=CARD, outline=RULE, width=1)
        art(dr, x + 6, lead_y + 6, lead_w - 12, 88)
        pill(dr, x + 8, lead_y + 100, tag, colour)
        head_font = face(F_SERIF_B, 16)
        assert dr.textlength(head, font=head_font) <= lead_w - 14, head
        dr.text((x + 8, lead_y + 120), head, font=head_font, fill=INK)
        para(dr, x + 8, lead_y + 148, body, face(F_SANS, 11.5), lead_w - 16, 14.5, cap=6)
        dr.text((x + 8, lead_y + lead_h - 16), src, font=face(F_MONO, 9), fill=FADE)

    # twelve sourced cards
    card_y, card_h, card_w = 490, 98, 240
    for i, (head, kind, colour, tag, body, src) in enumerate(CARD_STORIES):
        col, row = i % 4, i // 4
        x, y = 28 + col * (card_w + 9), card_y + row * (card_h + 6)
        dr.rectangle([x, y, x + card_w, y + card_h], fill=CARD, outline=RULE, width=1)
        glyph(dr, kind, x + 16, y + 16, 11, colour)
        head_font = face(F_SANS_B, 11)
        assert dr.textlength(head, font=head_font) <= card_w - 38, head
        dr.text((x + 32, y + 8), head, font=head_font, fill=INK)
        para(dr, x + 8, y + 27, body, face(F_SANS, 9.5), card_w - 16, 11, cap=5)
        dr.text((x + 8, y + card_h - 14), src, font=face(F_MONO, 8), fill=FADE)
        tag_font = face(F_SANS_B, 9)
        pill(dr, x + card_w - 8 - (dr.textlength(tag, font=tag_font) + 11), y + card_h - 18, tag, colour)

    # map (left) + dated briefs (right)
    band_y = 800
    dr.rectangle([28, band_y, 512, band_y + 118], fill=(233, 239, 241), outline=RULE, width=1)
    dr.text((36, band_y + 5), "WHERE SUNDAY HAPPENS", font=face(F_SANS_B, 11), fill=NAVY)
    for gx in range(58, 500, 34):
        for gy in range(band_y + 24, band_y + 116, 13):
            dr.point((gx, gy), fill=(182, 192, 198))
    for name, px, py, dx, dy in MAP_PINS:
        dr.ellipse([px - 3, band_y + py - 3, px + 3, band_y + py + 3], fill=RED)
        dr.text((px + dx, band_y + py + dy), name, font=face(F_SANS_B, 7.5), fill=INK)

    dr.text((524, band_y + 3), "THE DAY IN BRIEF \u2014 EVERY LINE DATED", font=face(F_SANS_B, 11), fill=NAVY)
    brief_font, tag_font = face(F_SANS, 8.5), face(F_SANS_B, 8)
    for i, (tag, txt) in enumerate(BRIEF_LINES):
        col, row = i % 2, i // 2
        x = 524 + col * 240
        y = band_y + 19 + row * 10
        dr.text((x, y), tag, font=tag_font, fill=RED)
        offset = dr.textlength(tag + " ", font=tag_font)
        assert dr.textlength(txt, font=brief_font) <= 232 - offset, txt
        dr.text((x + offset, y), txt, font=brief_font, fill=INK)

    # date check
    dc_y = 924
    dr.rectangle([28, dc_y, PAGE_W - 28, dc_y + 56], fill=(44, 40, 36))
    dr.text((40, dc_y + 4), "DATE CHECK \u2014 NOT SUNDAY NEWS, HOWEVER OFTEN IT IS DRESSED AS SUCH",
            font=face(F_SANS_B, 13), fill=PALE)
    dc_font = face(F_SANS, 8)
    for i, item in enumerate(REDATED):
        col, row = i % 4, i // 4
        x = 40 + col * 240
        y = dc_y + 23 + row * 11
        assert dr.textlength("\u2715 " + item, font=dc_font) <= 234, item
        dr.text((x, y), "\u2715 " + item, font=dc_font, fill=(245, 240, 230))

    dr.text((PAGE_W // 2, 988),
            "Method: every story framed by its genuine 6 December development \u00b7 Saturday labelled Saturday \u00b7 compiled Sunday morning WIB",
            font=face(F_SANS, 9.5), fill=FADE, anchor="ma")

    img = img.quantize(colors=96, method=Image.MEDIANCUT)
    img.save("entry.png", optimize=True)
    print("written entry.png")


if __name__ == "__main__":
    build()
