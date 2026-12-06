#!/usr/bin/env python3
"""THE WORLD TODAY - Sunday 6 December 2026. Draws the front page from scratch.

50 stories (3 leads + 12 illustrated + 35 also-on), all first reported 6 Dec 2026 UTC
unless marked otherwise. Content source: research-6dec-pm.md in this repo.
No network. Deterministic: same inputs -> same PNG bytes.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (26, 26, 26)
MUTED = (90, 86, 78)
RED = (179, 32, 44)
NAVY = (31, 58, 95)
GOLD = (178, 134, 44)
TEAL = (18, 110, 105)
RULE = (180, 172, 156)
TINT = (236, 230, 216)
TINT2 = (228, 236, 232)

FD = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(FD, "DejaVuSerif-Bold.ttf")
SERIF_R = os.path.join(FD, "DejaVuSerif.ttf")
SANS = os.path.join(FD, "DejaVuSans.ttf")
SANS_B = os.path.join(FD, "DejaVuSans-Bold.ttf")


def f(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, font, width, fill=INK, leading=None):
    lines = wrap(draw, text, font, width)
    lh = leading or int(font.size * 1.22)
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y


def trunc(draw, text, font, width):
    if draw.textlength(text, font=font) <= width:
        return text
    while text and draw.textlength(text + "...", font=font) > width:
        text = text[:-1]
    return text + "..."


# ---------------------------------------------------------------- data
LEADS = [
    dict(n=1, tag="ISRAEL / PALESTINE", field="Conflict",
         head="ISRAEL KILLS HAMAS MILITARY CHIEF IN GAZA",
         body="Nafez Sabih, chief of Hamas's military branch in Gaza, killed in an Israeli strike overnight. Al-Shifa hospital source reports at least four dead in a strike on a residential building.",
         conf="CONFIRMED", src="IDF, PM office via Horizon", kind="strike"),
    dict(n=2, tag="PAKISTAN", field="Conflict",
         head="EIGHT HOSTAGES KILLED AT REKO DIQ MINE",
         body="Separatist militants attacked the Reko Diq copper-and-gold mine in Balochistan; eight hostages killed (1 Australian, 2 South Africans, 5 Pakistanis). Government says all attackers dead.",
         conf="CONFIRMED", src="Govt via Horizon, TRT World", kind="mine"),
    dict(n=3, tag="MIDDLE EAST", field="Conflict",
         head="FIVE TANKERS ON FIRE OFF HORMUZ, IRAN CLAIMS",
         body="Iran's Revolutionary Guard claims five tankers caught fire in the Strait of Hormuz, carrying crude via unauthorised routes. An Indian tanker with 33 sailors was hit by a projectile; no casualties.",
         conf="CLAIM", src="IRGC via Horizon", kind="tanker"),
]

ILLU = [
    dict(n=4, tag="UKRAINE", field="Conflict",
         head="UKRAINE: 12 DEAD, KANIV DAM TARGETED",
         body="Russian drone and missile attacks since Friday evening; Kaniv hydroelectric dam on the Dnieper among the main targets.",
         conf="REPORTED", src="Horizon", kind="dam", lon=31.5, lat=49.5),
    dict(n=5, tag="MIDDLE EAST", field="Conflict",
         head="HOUTHIS THREATEN RIYADH TOWER AND ARAMCO HQ",
         body="Houthis threaten the Al-Faisaliah tower and Aramco HQ in Riyadh; coalition orders evacuation of a Sanaa fuel depot.",
         conf="REPORTED", src="Horizon", kind="tower", lon=46.7, lat=24.6),
    dict(n=6, tag="MIDDLE EAST", field="Politics",
         head="HEZBOLLAH LAUNCHES POLITICAL CAMPAIGN",
         body="After days of supporter protests that hurt 80+ security personnel, Hezbollah launches a campaign to defend its existence.",
         conf="REPORTED", src="Horizon, Reuters", kind="flag", lon=35.8, lat=33.9),
    dict(n=7, tag="ISRAEL", field="Politics",
         head="EISENKOT RACES SUNDAY DEADLINE",
         body="Gadi Eisenkot must form a government before the deadline set for this Sunday, 6 Dec; ultra-Orthodox leaders discuss his coalition.",
         conf="REPORTED", src="Horizon", kind="clock", lon=34.8, lat=31.0),
    dict(n=8, tag="AFRICA", field="Politics",
         head="GAMBIA VOTES, BARROW SEEKS THIRD TERM",
         body="Gambians vote in the presidential election; incumbent Adama Barrow seeks a third term against six other candidates.",
         conf="CONFIRMED", src="The Hindu via Horizon", kind="vote", lon=-16.5, lat=13.5),
    dict(n=9, tag="AUSTRALIA", field="Tech",
         head="AUSTRALIA UNDER-16 BAN HIT 1.5M ACCOUNTS",
         body="Meta deleted 1.5M+ Facebook and Instagram accounts in the first year of the under-16 social media ban.",
         conf="CONFIRMED", src="Meta via Horizon", kind="phone", lon=151.2, lat=-33.9),
    dict(n=10, tag="UK", field="Tech",
         head="MI6 CHIEF: AI POSES 'CATASTROPHIC' CYBER RISK",
         body="MI6 chief Blaise Metreweli warns artificial intelligence poses 'catastrophic' risks to global cybersecurity.",
         conf="REPORTED", src="ABC News Australia", kind="shield", lon=-0.1, lat=51.5),
    dict(n=11, tag="GLOBAL", field="Tech",
         head="OPENAI + ANTHROPIC RUSH ENCRYPTION UPGRADES",
         body="Both say researchers independently found vulnerabilities in the maths protecting internet communications; security overhauls accelerated.",
         conf="REPORTED", src="mins.news", kind="lock", lon=-122.4, lat=37.8),
    dict(n=12, tag="NORTH AMERICA", field="Sport",
         head="CANADA WOMEN WIN CONCACAF 3-1",
         body="Canada beat Jamaica 3-1 in the CONCACAF Women's Championship final - third title, first since 2010.",
         conf="CONFIRMED", src="Al Jazeera", kind="ball", lon=-79.4, lat=43.7),
    dict(n=13, tag="AFRICA", field="Migration",
         head="SENEGAL: PRESIDENT MEETS BARGNY FAMILIES",
         body="President Faye meets families after ~200 people died trying to reach Europe by sea - among the deadliest Atlantic tragedies in years.",
         conf="REPORTED", src="Horizon", kind="boat", lon=-17.3, lat=14.7),
    dict(n=14, tag="EUROPE", field="Migration",
         head="CHANNEL: THREE MIGRANTS DEAD IN TWO DAYS",
         body="Two men found dead after a small-boat attempt to reach the UK; died the day after a child's death during a crossing.",
         conf="REPORTED", src="Horizon", kind="boat", lon=1.6, lat=51.1),
    dict(n=15, tag="GLOBAL", field="Science",
         head="GAIA MAPS 2 BILLION STARS",
         body="ESA's Gaia mission releases half of its 11-year dataset, mapping about 2 billion stars.",
         conf="REPORTED", src="ESA via iqmia", kind="stars", lon=8.6, lat=49.9),
]

ALSO = [
    ("France halves tourist visas for Russians in 2027", "Europe", "Diplomacy", "CONFIRMED", "Horizon"),
    ("CIA's Ratcliffe: Russia unlikely to consider Ukraine deal until spring", "N. America", "Geopolitics", "REPORTED", "SCMP"),
    ("Lavrov: Moscow will 'never' accept Ukraine NATO membership", "Europe", "Diplomacy", "REPORTED", "Politico Europe"),
    ("UK considers backing Poland call for NATO to shoot down Russian missiles over Ukraine", "Europe", "Defence", "REPORTED", "Le Monde"),
    ("China fires water cannons at Philippine vessel in South China Sea", "Asia", "Conflict", "REPORTED", "The Hindu"),
    ("China coast guard expels Japanese fishing boat near disputed islands", "Asia", "Conflict", "REPORTED", "Xinhua"),
    ("Madagascar arrest warrant vs ex-president Rajoelina over five Boeing 777s to Iran", "Africa", "Justice", "REPORTED", "Jeune Afrique"),
    ("NZ Labour wins second recount, setback for PM Luxon", "Oceania", "Politics", "CONFIRMED", "Straits Times"),
    ("DRC fighting approaches Uvira, a year after Rwanda peace deal", "Africa", "Conflict", "REPORTED", "Horizon"),
    ("Venezuela: Machado convoy stoned during pilgrimage, no injuries", "Latin America", "Politics", "REPORTED", "Horizon"),
    ("Trump issues posthumous pardon for jazz icon Billie Holiday", "N. America", "Politics", "REPORTED", "iqmia"),
    ("Zelenskyy: Trump invited Putin to G20 summit but not Ukraine", "Europe", "Diplomacy", "REPORTED", "mins.news"),
    ("Iran's Araghchi hints at nuclear doctrine shift, warns of perilous moment", "Middle East", "Geopolitics", "REPORTED", "iqmia"),
    ("Iran calls US confrontation volatile as Doha Forum voices frustration", "Middle East", "Diplomacy", "REPORTED", "iqmia"),
    ("IDF, Shin Bet report killing two Hamas operatives in Gaza", "Middle East", "Conflict", "REPORTED", "iqmia"),
    ("ICC witness: Duterte controlled Davao police amid killings", "Asia", "Justice", "REPORTED", "iqmia"),
    ("Chinese immigrant chef dies after NYC subway attack; 12-year-old charged", "N. America", "Crime", "REPORTED", "iqmia"),
    ("Bondi Beach crowds mark shooting anniversary; man arrested at tribute", "Australia", "Society", "REPORTED", "ABC"),
    ("Australia surfer killed by shark at Handkerchief beach, NSW", "Australia", "Disaster", "REPORTED", "Horizon"),
    ("Ecuador floods and landslides, 1 dead, 3 missing, El Nino intensifies", "Latin America", "Disaster", "REPORTED", "Al Jazeera"),
    ("Portugal Azores flash floods injure 5, displace dozens", "Europe", "Disaster", "REPORTED", "Al Jazeera"),
    ("East Java market building collapse kills 3", "Asia", "Disaster", "REPORTED", "The Hindu"),
    ("South Australia hits 45C, fire reported at Tungkillo", "Australia", "Disaster", "REPORTED", "ABC"),
    ("Sri Lanka police arrest 120 in online-scam operation (39 Chinese, 79 Vietnamese)", "Asia", "Justice", "REPORTED", "Straits Times"),
    ("MH370 search operations resumed, families say", "Asia", "Society", "REPORTED", "Straits Times"),
    ("US launches audit of H-1B and PERM visa programs to track fraud", "N. America", "Politics", "REPORTED", "The Hindu"),
    ("Honda promotes Mahito Shikama to president from 1 Apr 2027", "Asia", "Markets", "REPORTED", "Japan Times"),
    ("Indonesia offers investors a $194bn project portfolio", "Asia", "Economy", "REPORTED", "The Hindu"),
    ("Fitch forecasts Oman hydrocarbon economy +12% in 2027", "Middle East", "Economy", "FORECAST", "The National"),
    ("Japan EVs exceed 5% of new car sales for the first time", "Asia", "Markets", "REPORTED", "Nikkei Asia"),
    ("South Korea exports expected to reach $1,400bn in 2027 (KITA)", "Asia", "Economy", "FORECAST", "Yonhap"),
    ("Briton Ryan Cornelius freed after 18 years in Dubai detention", "Middle East", "Justice", "REPORTED", "Guardian"),
    ("France 2027 budget: PM Lecornu press conference Monday; RN says it will not vote for it", "Europe", "Politics", "REPORTED", "Horizon"),
    ("Mercosur concerned over EU restrictive trade measures (Montevideo summit)", "Latin America", "Economy", "REPORTED", "Horizon"),
    ("Argentina: $1.1bn left banks in October, highest in a year", "Latin America", "Economy", "REPORTED", "Horizon"),
]

UTC_STRIP = [
    ("Overnight", "IDF: Hamas military chief killed in Gaza"),
    ("09:02", "TRT: Aoun warns against escalation"),
    ("09:23", "Al Jazeera: Canada women win CONCACAF 3-1"),
    ("09:25", "Reuters: Aoun urges de-escalation"),
    ("09:30", "TRT: Turkiye condemns Reko Diq attack"),
    ("12:03", "Horizon digest crawled (cutoff ~12:05 UTC)"),
]

NUMBERS = [
    ("8", "hostages killed at Reko Diq"),
    ("~200", "dead off Bargny"),
    ("1.5M", "accounts deleted in Australia"),
    ("2bn", "stars mapped by Gaia"),
    ("122", "ransomware claims in 48h"),
    ("40%", "Hormuz traffic of normal"),
    ("12", "dead in Ukraine strikes"),
    ("3", "migrants dead in the Channel"),
    ("5", "tankers on fire off Hormuz"),
    ("$43,793", "Bitcoin"),
]

MARKETS = [
    ("S&P 500", "7,297.07", "-1.47%"), ("Nasdaq", "24,186.78", "-2.37%"),
    ("Nikkei", "59,944.73", "-2.70%"), ("CAC 40", "8,347.4", "-0.22%"),
    ("DAX", "25,917.05", "+0.40%"), ("FTSE 100", "10,976.26", "+0.46%"),
    ("Brent", "$91.63", "-1.41%"), ("Gold", "$3,783.3", "+0.33%"),
    ("Bitcoin", "$43,793", "-2.91%"), ("Ethereum", "$1,392.59", "-1.63%"),
    ("Solana", "$58.93", "+1.75%"),
]

LEFT_OUT = [
    "F-16 crash near Strait of Hormuz (4 Dec)", "Friendly-fire probe into the F-16 (5 Dec)",
    "Pilot rescued (4 Dec)", "Nidal Hasan executed by firing squad (Sat 5 Dec)",
    "Trump names Waltz press secretary (Fri night 4 Dec)", "Stocks fall Friday, S&P -1.47% / Nasdaq -2.37% (5 Dec)",
    "Papua death toll 62 (police, Fri 5 Dec)", "Chelsea 3-0 Liverpool (Sat 5 Dec)",
    "Man City 1-1 Brentford (Sat 5 Dec)", "Raphinha's 100th Barcelona goal (Sat 5 Dec)",
    "Adesanya loses 5th straight, Kopylov wins (Sat 5 Dec)", "Lula medical procedures (Sat 5 Dec)",
    "Gaza tent camps flooded (5 Dec)", "Fujian tunnel fire, 26 dead (4-5 Dec)",
    "Thailand mall shooting itself (3 Dec)", "Hadjar maiden F1 pole, Abu Dhabi qualifying (Sat 5 Dec)",
    "Nvidia delays 10-Q filing / Taiwan probe (first reported 4 Dec)", "Bolton sentenced 6 months (4 Dec)",
    "Abby Choi verdict (4 Dec)", "Sarov nuclear-centre blast (4 Dec)",
    "India RBI +50bp to 6% (4 Dec)", "Tesla FSD rollout in China (4 Dec)",
    "King Charles AI principles (4 Dec)",
]

NOT_YET = [
    "F1 Abu Dhabi Grand Prix race, Sun 6 Dec 13:00 UTC (Hadjar on pole) - after the cutoff",
    "Arsenal v Tottenham, 200th North London derby, Sun 6 Dec - not yet played at the cutoff",
    "France 2027 budget press conference, Monday 7 Dec",
    "Gambia election results (polls closed, count ongoing)",
    "Waltz takes office 1 Jan 2027",
]

SOURCES = ("Horizon - Apprised - TRT World - Reuters - Al Jazeera - The Hindu - Straits Times - "
           "ABC News Australia - Le Monde - SCMP - Politico Europe - Jeune Afrique - The Guardian - "
           "Japan Times - Nikkei Asia - Yonhap - The National - Xinhua. Original drawings.")

LEAD_PINS = [(34.5, 31.5), (62.0, 29.0), (56.5, 26.5)]  # Gaza, Reko Diq, Hormuz

# ---------------------------------------------------------------- icons
def icon_strike(d, x, y, w, h):
    # night sky, building, explosion starburst
    d.rectangle([x, y, x + w, y + h], fill=(38, 44, 66))
    d.rectangle([x + w * 0.12, y + h * 0.45, x + w * 0.38, y + h], fill=(20, 22, 34))
    d.rectangle([x + w * 0.55, y + h * 0.30, x + w * 0.85, y + h], fill=(20, 22, 34))
    for bx, by in [(0.18, 0.55), (0.18, 0.68), (0.65, 0.42), (0.65, 0.56), (0.75, 0.42)]:
        d.rectangle([x + w * bx, y + h * by, x + w * bx + 5, y + h * by + 6], fill=(240, 200, 90))
    cx, cy = x + w * 0.70, y + h * 0.22
    for ang in range(0, 360, 30):
        import math
        r1, r2 = w * 0.10, w * 0.24
        a = math.radians(ang)
        d.line([cx, cy, cx + r2 * math.cos(a), cy + r2 * math.sin(a)], fill=(240, 170, 40), width=3)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(250, 210, 80))
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 240, 180))


def icon_mine(d, x, y, w, h):
    # mountain with open pit + headframe
    d.rectangle([x, y, x + w, y + h], fill=(214, 196, 160))
    d.polygon([(x, y + h), (x + w * 0.30, y + h * 0.18), (x + w * 0.62, y + h),
               (x + w * 0.78, y + h * 0.35), (x + w, y + h)], fill=(122, 88, 58))
    d.polygon([(x + w * 0.30, y + h * 0.18), (x + w * 0.42, y + h * 0.45),
               (x + w * 0.20, y + h * 0.45)], fill=(240, 235, 220))
    d.ellipse([x + w * 0.44, y + h * 0.42, x + w * 0.60, y + h * 0.58], fill=(60, 45, 32))
    d.line([x + w * 0.70, y + h * 0.55, x + w * 0.70, y + h * 0.95], fill=(40, 30, 20), width=3)
    d.line([x + w * 0.70, y + h * 0.55, x + w * 0.86, y + h * 0.80], fill=(40, 30, 20), width=3)
    d.rectangle([x + w * 0.66, y + h * 0.50, x + w * 0.74, y + h * 0.58], fill=(179, 32, 44))


def icon_tanker(d, x, y, w, h):
    # sea, tanker, flames
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(196, 214, 226))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(31, 58, 95))
    for i in range(4):
        d.arc([x + w * (0.05 + i * 0.24), y + h * 0.62, x + w * (0.25 + i * 0.24), y + h * 0.86],
              0, 180, fill=(150, 190, 215), width=2)
    d.rectangle([x + w * 0.12, y + h * 0.48, x + w * 0.88, y + h * 0.68], fill=(140, 40, 35))
    d.rectangle([x + w * 0.68, y + h * 0.30, x + w * 0.82, y + h * 0.48], fill=(200, 200, 195))
    d.line([x + w * 0.75, y + h * 0.18, x + w * 0.75, y + h * 0.30], fill=(60, 60, 60), width=2)
    for fx, fh in [(0.22, 0.30), (0.35, 0.38), (0.50, 0.28)]:
        d.polygon([(x + w * fx, y + h * 0.48),
                   (x + w * (fx - 0.06), y + h * (0.48 - fh)),
                   (x + w * (fx + 0.02), y + h * (0.48 - fh * 0.7)),
                   (x + w * (fx + 0.07), y + h * (0.48 - fh))], fill=(240, 140, 30))
        d.polygon([(x + w * fx, y + h * 0.48),
                   (x + w * (fx - 0.03), y + h * (0.48 - fh * 0.6)),
                   (x + w * (fx + 0.03), y + h * (0.48 - fh * 0.6))], fill=(250, 210, 60))


def icon_dam(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(178, 205, 224))
    d.polygon([(x + w * 0.10, y + h * 0.35), (x + w * 0.90, y + h * 0.35),
               (x + w * 0.78, y + h * 0.95), (x + w * 0.22, y + h * 0.95)], fill=(120, 125, 130))
    d.rectangle([x + w * 0.10, y + h * 0.35, x + w * 0.90, y + h * 0.45], fill=(90, 95, 100))
    for i in range(3):
        d.line([x + w * (0.32 + i * 0.18), y + h * 0.48, x + w * (0.30 + i * 0.18), y + h * 0.92],
               fill=(220, 235, 245), width=3)
    d.ellipse([x + w * 0.68, y + h * 0.08, x + w * 0.86, y + h * 0.26], fill=(250, 210, 80))


def icon_tower(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 214, 196))
    d.rectangle([x + w * 0.30, y + h * 0.18, x + w * 0.62, y + h], fill=(70, 85, 110))
    d.polygon([(x + w * 0.30, y + h * 0.18), (x + w * 0.46, y + h * 0.02),
               (x + w * 0.62, y + h * 0.18)], fill=(50, 62, 85))
    for r in range(5):
        for c in range(2):
            d.rectangle([x + w * (0.35 + c * 0.11), y + h * (0.28 + r * 0.13),
                         x + w * (0.42 + c * 0.11), y + h * (0.35 + r * 0.13)], fill=(250, 210, 90))
    d.rectangle([x + w * 0.72, y + h * 0.55, x + w * 0.92, y + h], fill=(110, 110, 105))
    d.rectangle([x + w * 0.75, y + h * 0.60, x + w * 0.89, y + h * 0.68], fill=(240, 235, 220))


def icon_flag(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
    d.line([x + w * 0.30, y + h * 0.10, x + w * 0.30, y + h * 0.92], fill=(60, 55, 45), width=3)
    d.polygon([(x + w * 0.30, y + h * 0.12), (x + w * 0.88, y + h * 0.24),
               (x + w * 0.30, y + h * 0.42)], fill=(0, 122, 61))
    d.polygon([(x + w * 0.30, y + h * 0.12), (x + w * 0.88, y + h * 0.24),
               (x + w * 0.30, y + h * 0.42)], outline=(255, 255, 255))
    d.ellipse([x + w * 0.42, y + h * 0.18, x + w * 0.54, y + h * 0.30], fill=(255, 255, 255))
    d.ellipse([x + w * 0.68, y + h * 0.55, x + w * 0.86, y + h * 0.73], fill=(179, 32, 44))
    d.ellipse([x + w * 0.70, y + h * 0.57, x + w * 0.84, y + h * 0.71], fill=(232, 226, 210))
    d.ellipse([x + w * 0.74, y + h * 0.61, x + w * 0.80, y + h * 0.67], fill=(179, 32, 44))


def icon_clock(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
    cx, cy, r = x + w * 0.5, y + h * 0.52, min(w, h) * 0.34
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=(26, 26, 26), width=3)
    for ang in (0, 90, 180, 270):
        import math
        a = math.radians(ang)
        d.line([cx + (r - 4) * math.cos(a), cy + (r - 4) * math.sin(a),
                cx + (r - 1) * math.cos(a), cy + (r - 1) * math.sin(a)], fill=(26, 26, 26), width=2)
    d.line([cx, cy, cx, cy - r * 0.62], fill=(179, 32, 44), width=3)
    d.line([cx, cy, cx + r * 0.55, cy], fill=(26, 26, 26), width=3)
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(179, 32, 44))


def icon_vote(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 226))
    d.rectangle([x + w * 0.22, y + h * 0.45, x + w * 0.78, y + h * 0.92], fill=(120, 70, 40))
    d.rectangle([x + w * 0.16, y + h * 0.36, x + w * 0.84, y + h * 0.47], fill=(150, 90, 50))
    d.rectangle([x + w * 0.42, y + h * 0.40, x + w * 0.58, y + h * 0.43], fill=(26, 26, 26))
    d.polygon([(x + w * 0.42, y + h * 0.10), (x + w * 0.58, y + h * 0.10),
               (x + w * 0.56, y + h * 0.36), (x + w * 0.44, y + h * 0.36)], fill=(255, 255, 255),
              outline=(26, 26, 26))
    d.line([x + w * 0.47, y + h * 0.26, x + w * 0.51, y + h * 0.31, x + w * 0.58, y + h * 0.18],
           fill=(179, 32, 44), width=3)
    d.text((x + w * 0.5, y + h * 0.70), "VOTE", font=f(SANS_B, 10), fill=(255, 255, 255), anchor="mm")


def icon_phone(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 210))
    d.rounded_rectangle([x + w * 0.32, y + h * 0.08, x + w * 0.68, y + h * 0.92],
                        radius=6, fill=(40, 44, 56))
    d.rectangle([x + w * 0.37, y + h * 0.16, x + w * 0.63, y + h * 0.76], fill=(120, 200, 220))
    d.ellipse([x + w * 0.44, y + h * 0.80, x + w * 0.56, y + h * 0.86], fill=(200, 200, 200))
    d.line([x + w * 0.18, y + h * 0.10, x + w * 0.82, y + h * 0.90], fill=(179, 32, 44), width=5)
    d.text((x + w * 0.5, y + h * 0.46), "16-", font=f(SANS_B, 11), fill=(26, 26, 26), anchor="mm")


def icon_shield(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 222, 232))
    cx = x + w * 0.5
    d.polygon([(cx - w * 0.26, y + h * 0.12), (cx + w * 0.26, y + h * 0.12),
               (cx + w * 0.26, y + h * 0.50), (cx, y + h * 0.88),
               (cx - w * 0.26, y + h * 0.50)], fill=(31, 58, 95))
    d.polygon([(cx - w * 0.18, y + h * 0.22), (cx + w * 0.18, y + h * 0.22),
               (cx + w * 0.18, y + h * 0.50), (cx, y + h * 0.76),
               (cx - w * 0.18, y + h * 0.50)], fill=(240, 200, 60))
    d.text((cx, y + h * 0.46), "!", font=f(SANS_B, 16), fill=(31, 58, 95), anchor="mm")


def icon_lock(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 214, 196))
    d.arc([x + w * 0.32, y + h * 0.10, x + w * 0.68, y + h * 0.55], 180, 360, fill=(60, 60, 60), width=5)
    d.rounded_rectangle([x + w * 0.24, y + h * 0.42, x + w * 0.76, y + h * 0.90],
                        radius=5, fill=(179, 32, 44))
    d.ellipse([x + w * 0.45, y + h * 0.56, x + w * 0.55, y + h * 0.66], fill=(255, 255, 255))
    d.rectangle([x + w * 0.475, y + h * 0.64, x + w * 0.525, y + h * 0.78], fill=(255, 255, 255))
    for i, xx in enumerate((0.12, 0.88)):
        d.text((x + w * xx, y + h * 0.20), "01" if i == 0 else "10", font=f(SANS_B, 9),
               fill=(90, 86, 78), anchor="mm")


def icon_ball(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 228, 214))
    cx, cy, r = x + w * 0.5, y + h * 0.52, min(w, h) * 0.34
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255), outline=(26, 26, 26), width=2)
    d.polygon([(cx, cy - r * 0.45), (cx + r * 0.43, cy - r * 0.14), (cx + r * 0.26, cy + r * 0.36),
               (cx - r * 0.26, cy + r * 0.36), (cx - r * 0.43, cy - r * 0.14)], fill=(26, 26, 26))
    d.ellipse([cx - r * 0.14, cy - r * 0.14, cx + r * 0.14, cy + r * 0.14], fill=(26, 26, 26))
    d.text((cx, y + h * 0.10), "3 - 1", font=f(SANS_B, 11), fill=(179, 32, 44), anchor="mm")


def icon_boat(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.60], fill=(196, 214, 226))
    d.rectangle([x, y + h * 0.60, x + w, y + h], fill=(31, 58, 95))
    for i in range(3):
        d.arc([x + w * (0.06 + i * 0.30), y + h * 0.66, x + w * (0.32 + i * 0.30), y + h * 0.94],
              0, 180, fill=(150, 190, 215), width=2)
    d.polygon([(x + w * 0.15, y + h * 0.58), (x + w * 0.85, y + h * 0.58),
               (x + w * 0.72, y + h * 0.78), (x + w * 0.28, y + h * 0.78)], fill=(120, 70, 40))
    d.line([x + w * 0.5, y + h * 0.14, x + w * 0.5, y + h * 0.58], fill=(60, 55, 45), width=2)
    d.polygon([(x + w * 0.5, y + h * 0.16), (x + w * 0.80, y + h * 0.50),
               (x + w * 0.5, y + h * 0.50)], fill=(255, 255, 255))


def icon_stars(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 28, 52))
    import math, random
    rnd = random.Random(6)
    for _ in range(26):
        sx, sy = x + rnd.uniform(0, w), y + rnd.uniform(0, h)
        r = rnd.choice([1, 1, 1.5, 2])
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 255))
    cx, cy = x + w * 0.5, y + h * 0.55
    d.ellipse([cx - 10, cy - 7, cx + 10, cy + 7], fill=(200, 205, 215))
    d.rectangle([cx - 16, cy - 3, cx + 16, cy + 3], fill=(150, 155, 170))
    d.polygon([(cx + 16, cy - 3), (cx + 26, cy - 8), (cx + 26, cy + 2), (cx + 16, cy + 3)],
              fill=(240, 200, 60))
    d.text((x + w * 0.5, y + h * 0.14), "2bn STARS", font=f(SANS_B, 9),
           fill=(250, 210, 80), anchor="mm")


ICONS = dict(strike=icon_strike, mine=icon_mine, tanker=icon_tanker, dam=icon_dam,
             tower=icon_tower, flag=icon_flag, clock=icon_clock, vote=icon_vote,
             phone=icon_phone, shield=icon_shield, lock=icon_lock, ball=icon_ball,
             boat=icon_boat, stars=icon_stars)

# ---------------------------------------------------------------- dotted map
# coarse equirectangular land grid, 60 cols (lon -180..180) x 24 rows (lat 80..-50)
LAND = [
    "              ###  ##                 ###########          ",
    "   ####   ######## ###    ##  #########################    ",
    "   #####  ######### ##      ####################### ##     ",
    "    ####  #########  #       ######################        ",
    "     ###  #########         #####################          ",
    "      ##   ########         ####################  ##       ",
    "       #   ########         ###################   #        ",
    "        #   #######         #########  ##########          ",
    "         #   ######  ########  ######   #########          ",
    "         ###  ##### #########  ####     ########           ",
    "          ###  ####  ########  ###      #######            ",
    "           ##   ###  ########   ##       ######            ",
    "            ####  ## #########   #       #####             ",
    "             ####  ##########          ########           ",
    "             ####  #########           #########          ",
    "             ####  ########            ########           ",
    "             ####   #######            ########           ",
    "             ####   ######  #          #######             ",
    "              ###   ######             ######              ",
    "              ###   #####              #####   #           ",
    "              ##    ####               ####    #           ",
    "              ##                       #       #           ",
    "              ##                                           ",
    "              #                                            ",
]


def draw_map(d, x0, y0, w, h, pins):
    cols, rows = 60, 24
    cw, ch = w / cols, h / rows
    for r, row in enumerate(LAND):
        for c, ch_ in enumerate(row):
            if ch_ == "#":
                cx, cy = x0 + (c + 0.5) * cw, y0 + (r + 0.5) * ch
                d.ellipse([cx - 1.8, cy - 1.8, cx + 1.8, cy + 1.8], fill=(120, 118, 108))
    for n, (lon, lat) in pins:
        px = x0 + (lon + 180) / 360 * w
        py = y0 + (80 - lat) / 130 * h
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=(255, 255, 255), width=1)
        d.text((px, py), str(n), font=f(SANS_B, 8), fill=(255, 255, 255), anchor="mm")

# ---------------------------------------------------------------- layout
M = 24
CW = W - 2 * M  # 976


def region_of(tag):
    t = tag.upper()
    if t in ("MIDDLE EAST", "ISRAEL", "ISRAEL / PALESTINE"):
        return "Middle East"
    if t in ("EUROPE", "UK", "UKRAINE"):
        return "Europe"
    if t in ("ASIA", "PAKISTAN"):
        return "Asia"
    if t == "AFRICA":
        return "Africa"
    if t in ("NORTH AMERICA", "N. AMERICA"):
        return "North America"
    if t == "LATIN AMERICA":
        return "Latin America"
    if t in ("AUSTRALIA", "OCEANIA"):
        return "Oceania"
    return "Global"


def counts():
    regions, fields = {}, {}
    for s in LEADS:
        regions[region_of(s["tag"])] = regions.get(region_of(s["tag"]), 0) + 1
        fields[s["field"]] = fields.get(s["field"], 0) + 1
    for s in ILLU:
        regions[region_of(s["tag"])] = regions.get(region_of(s["tag"]), 0) + 1
        fields[s["field"]] = fields.get(s["field"], 0) + 1
    for (_h, r, f_, _c, _s) in ALSO:
        regions[region_of(r)] = regions.get(region_of(r), 0) + 1
        fields[f_] = fields.get(f_, 0) + 1
    return regions, fields


def build(path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    regions, fields = counts()
    assert sum(regions.values()) == 50, regions
    assert sum(fields.values()) == 50, fields

    # ---- masthead
    d.text((M, 14), "THE WORLD TODAY", font=f(SERIF, 38), fill=INK)
    d.text((W - M, 18), "SUNDAY 6 DECEMBER 2026", font=f(SANS_B, 15), fill=INK, anchor="ra")
    d.text((W - M, 40), "50 STORIES  ·  7 REGIONS  ·  DATE-CHECKED",
           font=f(SANS_B, 10), fill=RED, anchor="ra")
    d.line([M, 62, W - M, 62], fill=INK, width=2)

    # ---- subhead
    sub = ("Israel kills Hamas's military chief, eight hostages dead at Reko Diq, five tankers "
           "burn off Hormuz \u2014 every story here happened, or was first reported, on this day.")
    draw_wrapped(d, M, 68, sub, f(SERIF_R, 13), CW, leading=16)

    # ---- UTC strip (2 rows of 3)
    y = 100
    d.rectangle([M, y, W - M, y + 36], fill=NAVY)
    d.text((M + 8, y + 4), "THE DAY IN UTC", font=f(SANS_B, 10), fill=(250, 210, 80))
    items = [f"{t}  {s}" for t, s in UTC_STRIP]
    colw = (CW - 130) // 3
    for i, it in enumerate(items):
        cx = M + 130 + (i % 3) * colw
        cy = y + 5 + (i // 3) * 15
        d.text((cx, cy), trunc(d, it, f(SANS, 8), colw - 8), font=f(SANS, 8), fill=(255, 255, 255))

    # ---- leads
    y0 = 140
    colw = (CW - 24) // 3
    for i, L in enumerate(LEADS):
        x = M + i * (colw + 12)
        d.text((x, y0), f"{L['n']}", font=f(SANS_B, 11), fill=RED)
        d.text((x + 16, y0), L["tag"], font=f(SANS_B, 10), fill=RED)
        d.text((x + colw, y0), L["conf"], font=f(SANS_B, 9), fill=MUTED, anchor="ra")
        # draw the illustration on its own layer so nothing can spill out
        layer = Image.new("RGB", (colw, 74), PAPER)
        ld = ImageDraw.Draw(layer)
        ICONS[L["kind"]](ld, 0, 0, colw, 74)
        img.paste(layer, (x, y0 + 16))
        hy = y0 + 96
        hy = draw_wrapped(d, x, hy, L["head"], f(SANS_B, 14), colw, leading=16)
        lines = wrap(d, L["body"], f(SANS, 10), colw)[:3]
        by = hy + 2
        for ln in lines:
            d.text((x, by), ln, font=f(SANS, 10), fill=INK)
            by += 12
        d.text((x, by + 1), f"Source: {L['src']}", font=f(SANS, 8), fill=MUTED)

    # ---- illustrated 12
    y0 = 326
    d.text((M, y0), "12 MORE, DRAWN", font=f(SANS_B, 11), fill=INK)
    d.text((W - M, y0), "EACH WITH ITS PLACE ON THE MAP BELOW",
           font=f(SANS, 9), fill=MUTED, anchor="ra")
    d.line([M, y0 + 14, W - M, y0 + 14], fill=RULE, width=1)
    cellw, cellh = (CW - 36) // 4, 58
    for i, s in enumerate(ILLU):
        cx = M + (i % 4) * (cellw + 12)
        cy = y0 + 20 + (i // 4) * cellh
        ICONS[s["kind"]](d, cx, cy, 46, 46)
        tx = cx + 52
        tw = cellw - 52
        d.text((tx, cy), f"{s['n']}  {s['tag']}", font=f(SANS_B, 8), fill=RED)
        hl = wrap(d, s["head"], f(SANS_B, 10), tw)[:2]
        yy = cy + 11
        for ln in hl:
            d.text((tx, yy), ln, font=f(SANS_B, 10), fill=INK)
            yy += 12
        bl = wrap(d, s["body"], f(SANS, 8), tw)[:1]
        for ln in bl:
            d.text((tx, yy), ln, font=f(SANS, 8), fill=MUTED)
            yy += 10
        d.text((tx, yy), f"{s['conf']} · {s['src']}", font=f(SANS, 7), fill=MUTED)

    # ---- map + right rail
    y0 = 520
    d.text((M, y0), "WHERE IT HAPPENED", font=f(SANS_B, 11), fill=INK)
    d.text((M + 150, y0), "NUMBERED PINS 1\u201315 = THE DRAWN STORIES ABOVE",
           font=f(SANS, 9), fill=MUTED)
    mapw, maph = 620, 108
    draw_map(d, M, y0 + 16, mapw, maph,
             [(n, p) for n, p in zip(range(1, 4), LEAD_PINS)] +
             [(s["n"], (s["lon"], s["lat"])) for s in ILLU])
    d.rectangle([M, y0 + 16, M + mapw, y0 + 16 + maph], outline=RULE, width=1)
    reg_line = "BY REGION   " + "  ·  ".join(
        f"{k} {v}" for k, v in sorted(regions.items(), key=lambda kv: -kv[1]))
    fld_line = "BY FIELD   " + "  ·  ".join(
        f"{k} {v}" for k, v in sorted(fields.items(), key=lambda kv: -kv[1])[:9])
    d.text((M, y0 + 128), trunc(d, reg_line, f(SANS, 8), mapw), font=f(SANS, 8), fill=INK)
    d.text((M, y0 + 140), trunc(d, fld_line, f(SANS, 8), mapw), font=f(SANS, 8), fill=INK)

    rx = M + mapw + 16
    rw = W - M - rx
    d.text((rx, y0), "THE DAY IN NUMBERS", font=f(SANS_B, 11), fill=INK)
    ncol = 5
    ncell = rw // ncol
    for i, (v, lab) in enumerate(NUMBERS):
        nx = rx + (i % ncol) * ncell
        ny = y0 + 15 + (i // ncol) * 28
        d.text((nx, ny), v, font=f(SANS_B, 11), fill=RED)
        ll = wrap(d, lab, f(SANS, 7), ncell - 4)[:2]
        ly = ny + 12
        for ln in ll:
            d.text((nx, ly), ln, font=f(SANS, 7), fill=MUTED)
            ly += 8
    my = y0 + 73
    d.text((rx, my), "MARKETS \u2014 FRIDAY'S CLOSE", font=f(SANS_B, 10), fill=INK)
    d.text((W - M, my + 1), "SUNDAY: MARKETS SHUT", font=f(SANS, 7), fill=MUTED, anchor="ra")
    mcol = rw // 2
    for i, (name, val, chg) in enumerate(MARKETS):
        mx = rx + (i % 2) * mcol
        yy = my + 12 + (i // 2) * 10
        d.text((mx, yy), name, font=f(SANS, 8), fill=INK)
        chw = d.textlength(chg, font=f(SANS_B, 8))
        d.text((mx + mcol - 2, yy), chg, font=f(SANS_B, 8),
               fill=RED if chg.startswith("-") else TEAL, anchor="ra")
        d.text((mx + mcol - 6 - chw, yy), val, font=f(SANS, 8), fill=INK, anchor="ra")

    # ---- also-on
    y0 = 672
    d.text((M, y0), "ALSO ON SUNDAY 6 DECEMBER \u2014 35 MORE", font=f(SANS_B, 11), fill=INK)
    d.line([M, y0 + 14, W - M, y0 + 14], fill=RULE, width=1)
    acol = (CW - 24) // 3
    for i, (head, reg, fld, conf, src) in enumerate(ALSO):
        ax = M + (i % 3) * (acol + 12)
        ay = y0 + 20 + (i // 3) * 14
        d.text((ax, ay), f"A{i + 1}", font=f(SANS_B, 8), fill=RED)
        tag = f" \u2014 {conf} · {src}"
        tagw = d.textlength(tag, font=f(SANS, 8))
        htxt = trunc(d, head, f(SANS, 8), acol - 24 - tagw)
        d.text((ax + 22, ay), htxt + tag, font=f(SANS, 8), fill=INK)

    # ---- date check
    y0 = 856
    d.rectangle([M, y0, W - M, y0 + 112], outline=RED, width=2)
    d.text((M + 8, y0 + 5), "DATE CHECK \u2014 PROOF THIS PAGE IS ABOUT TODAY, 6 DECEMBER ONLY",
           font=f(SANS_B, 10), fill=RED)
    d.text((M + 8, y0 + 19), "LEFT OUT \u2014 first reported 5 Dec or earlier:",
           font=f(SANS_B, 8), fill=INK)
    dcol = (CW - 16 - 24) // 4
    for i, item in enumerate(LEFT_OUT):
        lx = M + 8 + (i % 4) * dcol
        ly = y0 + 31 + (i // 4) * 10
        d.text((lx, ly), "\u2022 " + trunc(d, item, f(SANS, 7), dcol - 8),
               font=f(SANS, 7), fill=MUTED)
    draw_wrapped(d, M + 8, y0 + 93,
                 "NOT YET \u2014 " + "  ·  ".join(NOT_YET),
                 f(SANS, 7), CW - 16, leading=9)

    # ---- how sure + sources
    y0 = 972
    d.text((M, y0), "HOW SURE \u2014 CONFIRMED = official or two outlets agree  ·  REPORTED = one outlet, "
                    "widely carried  ·  CLAIM = one side asserts it  ·  OFFICIAL = government statement  "
                    "·  FORECAST = scheduled or predicted",
           font=f(SANS, 8), fill=INK)
    d.text((M, y0 + 12), "SOURCES: ", font=f(SANS_B, 8), fill=INK)
    sw = d.textlength("SOURCES: ", font=f(SANS_B, 8))
    draw_wrapped(d, M + sw, y0 + 12, SOURCES, f(SANS, 8), CW - sw, leading=10)
    d.line([M, 1012, W - M, 1012], fill=RULE, width=1)
    d.text((M, 1015), "THE WORLD TODAY \u2014 SUNDAY 6 DECEMBER 2026 \u2014 50 STORIES, DATE-CHECKED",
           font=f(SANS, 7), fill=MUTED)

    img.save(path)
    return img


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    build(out)
    print("wrote", out)
