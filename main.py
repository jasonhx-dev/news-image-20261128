# NEWS-IMAGE-20261128 — "The World Today", Saturday 28 November 2026.
#
# Entry for make.fun's "Sum up 28 November's world news in one image"
# bounty ($100 in USDC, 50 places). The program writes one image,
# /output/entry.png (1024x1024 PNG, under 1 MiB): a newspaper front page
# summing up the day's world news — 35 dated stories across 8 regions,
# with a lead story, two secondary leads, a region-by-region brief and a
# "day in numbers" box. Every story is dated 28 November 2026 and is
# sourced in SOURCES.md.
#
# How it works: render() draws the front page from the STORIES data below
# with Pillow (deterministic: fixed layout, fixed fonts, no timestamps,
# no network, no randomness). If Pillow or the DejaVu fonts are missing
# in the grading sandbox, main() falls back to copying the pre-rendered
# entry.png shipped beside this file, so the program still writes the
# same image. Either path writes identical bytes on repeated runs.
#
# Run locally with:  rm -rf out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# Requires Python 3.13 (3.12 works too) and Pillow for the render path.

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUT_PATH = os.path.join(OUT_DIR, "entry.png")

# ---------------------------------------------------------------- stories
# (headline, summary) — headlines are one line on the page; summaries only
# exist for the three lead stories. Every story happened on, or was first
# reported in full on, Saturday 28 November 2026. Sources: SOURCES.md.

LEAD = {
    "kicker": "LEAD  ·  TAIWAN",
    "headline": "TAIWAN VOTES — AND CHINA WATCHES",
    "summary": (
        "Taipei mayor Chiang Wan-an (KMT) is re-elected with 53.7% of the vote, "
        "beating the DPP's Puma Shen (45.7%) as turnout hits 72.1%. The KMT takes "
        "11 of 22 city and county seats, but the DPP doubles to 10 and flips "
        "Taichung — as Chinese warplanes fly around the island on polling day."
    ),
}

SECOND = [
    {
        "kicker": "MIDDLE EAST  ·  28 NOV",
        "headline": "US DISABLES SHIP BREACHING IRAN BLOCKADE",
        "summary": (
            "US Central Command says an aircraft fired precision munitions at the "
            "Palau-flagged Pacific Archer in the Gulf of Oman as it tried to "
            "breach the Iran blockade. Video posted 28 Nov."
        ),
    },
    {
        "kicker": "MARKETS  ·  28 NOV",
        "headline": "BLACK FRIDAY SMASHES RECORD: $13.1BN ONLINE",
        "summary": (
            "US shoppers spend a record $13.1bn online on Black Friday, up 11.1% "
            "on last year and ahead of Adobe's $12.9bn forecast. The Dow jumps 592 "
            "points to 50,775."
        ),
    },
]

# region: (title, colour, [headlines]) — headlines are one line each.
REGIONS = [
    ("MIDDLE EAST", "#8b5a2b", [
        "MSF: two aid workers killed in strike outside Gaza clinic",
        "Hamas says Israel tried to kill chief's son in Gaza",
        "Houthis say 11 killed, children among them, in air raid",
        "Bahrain base stays at minimal staffing after Iran strikes",
        "Netanyahu weighs offering Eisenkot rotating PM deal",
    ]),
    ("UKRAINE & RUSSIA", "#1d4ed8", [
        "Russia claims it downed 1,246 drones — unverified",
        "Russian assault on Kyiv kills 1, injures 5; 9 dead in Ukraine",
        "Zelenskyy urges US to press Russia, queries Trump on Putin",
        "Putin attends handover of nuclear sub Perm at Sevmash",
        "FSB widens secrets list to military pay, prisoner recruits",
    ]),
    ("ASIA-PACIFIC", "#0d7a5f", [
        "School blast in Kunar, Afghanistan kills 7, wounds 97",
        "Airstrike on Myanmar wedding venue kills about 20",
        "First witness to testify as Duterte ICC trial opens 30 Nov",
        "Philippines to China: we choose our own defence partners",
        "Somali pirates hijack UAE ship off Yemen",
    ]),
    ("INDIA", "#c2410c", [
        "Gandhi calls 850-seat Lok Sabha plan 'BJP escape plan'",
        "INDIA bloc to oppose delimitation bill; seats frozen to 2051",
        "Karthigai Deepam lit under court watch in Tamil Nadu",
    ]),
    ("AMERICAS", "#6d28d9", [
        "Hackers breach US Air Force's Cloud One platform",
        "18 fall ill after Thanksgiving lunch at Florida medical centre",
        "Puerto Ricans join 'Day of National Outrage' protest",
        "Argentina court rejects bid to halt Falklands oil drilling",
        "Quebec upholds ban on religious symbols for state workers",
    ]),
    ("EUROPE", "#0369a1", [
        "EU defers €45bn Ukraine aid to year-end; 3 hold out",
        "European Parliament backs €25bn foreign aid boost",
        "Belgian rail stations hit by major IT outage",
        "Google told to halt Belgian datacentre over permit",
    ]),
    ("MARKETS, TECH & SPORT", "#15803d", [
        "OpenAI accuses Apple of stealing trade secrets in lawsuit",
        "OpenAI claims 9 maths breakthroughs before proof checks",
        "UN chief urges global AI rules within one year",
        "Italy reach Davis Cup final after beating Czechia 2–1",
        "Brentford thrash Man Utd 4–0 on Pochettino's horror debut",
    ]),
]

NUMBERS = [
    ("$13.1bn", "US Black Friday online sales, +11.1%"),
    ("72.1%", "turnout in the Taipei mayoral race"),
    ("1,246", "drones Russia claims to have downed"),
    ("97", "wounded in the Kunar school blast"),
]

FOOTER_SOURCES = (
    "Sources: Reuters · AP · BBC · The Hindu · NDTV · CNA · Nikkei Asia · "
    "Straits Times · Adobe Analytics · TASS · MSF · Wikipedia — "
    "All stories dated 28 November 2026"
)

# ---------------------------------------------------------------- drawing

PAPER = (246, 241, 231)
INK = (17, 17, 17)
GREY = (90, 86, 78)
RED = (185, 28, 28)
RULE = (17, 17, 17)
CARD_BG = (255, 255, 255)
W, H = 1024, 1024
M = 24  # side margin


def _fonts():
    from PIL import ImageFont

    base = "/usr/share/fonts/truetype/dejavu/"
    return {
        "mast": ImageFont.truetype(base + "DejaVuSerif-Bold.ttf", 56),
        "date": ImageFont.truetype(base + "DejaVuSans-Bold.ttf", 13),
        "kick": ImageFont.truetype(base + "DejaVuSans-Bold.ttf", 13),
        "lead": ImageFont.truetype(base + "DejaVuSerif-Bold.ttf", 29),
        "lead_body": ImageFont.truetype(base + "DejaVuSans.ttf", 15),
        "card_kick": ImageFont.truetype(base + "DejaVuSans-Bold.ttf", 12),
        "card_head": ImageFont.truetype(base + "DejaVuSerif-Bold.ttf", 19),
        "card_body": ImageFont.truetype(base + "DejaVuSans.ttf", 13),
        "sect": ImageFont.truetype(base + "DejaVuSans-Bold.ttf", 14),
        "story": ImageFont.truetype(base + "DejaVuSans.ttf", 13),
        "num_big": ImageFont.truetype(base + "DejaVuSerif-Bold.ttf", 24),
        "num_small": ImageFont.truetype(base + "DejaVuSans.ttf", 11),
        "foot": ImageFont.truetype(base + "DejaVuSans.ttf", 11),
    }


def _wrap(draw, text, font, width):
    """Greedy word wrap; returns a list of lines that fit in width."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def _fit_one_line(draw, text, font, width, suffix=" · 28 Nov"):
    """Shorten text with an ellipsis so text+suffix fits on one line."""
    full = text + suffix
    if draw.textlength(full, font=font) <= width:
        return full
    while text and draw.textlength(text + "…" + suffix, font=font) > width:
        text = text[:-1].rstrip()
    return text + "…" + suffix


def _draw_ballot(draw, x, y, s):
    """Simple ballot-box scene: box, slot, ballot paper, check mark."""
    from PIL import ImageDraw  # noqa: F401  (kept local for clarity)
    box_c, paper_c = (30, 58, 95), (255, 255, 255)
    # ballot paper sliding into the slot
    draw.polygon([(x + 60, y + 8), (x + 150, y + 8), (x + 138, y + 62),
                  (x + 48, y + 62)], fill=paper_c, outline=INK, width=2)
    draw.line([(x + 72, y + 26), (x + 128, y + 26)], fill=INK, width=2)
    draw.line([(x + 76, y + 40), (x + 118, y + 40)], fill=INK, width=2)
    # check mark on the paper
    draw.line([(x + 82, y + 52), (x + 92, y + 60), (x + 112, y + 30)],
              fill=RED, width=4)
    # box body
    draw.rectangle([x, y + 62, x + 190, y + 168], fill=box_c, outline=INK, width=2)
    draw.rectangle([x - 8, y + 52, x + 198, y + 68], fill=(20, 42, 70),
                   outline=INK, width=2)
    # "VOTE" on the box
    draw.text((x + 66, y + 104), "VOTE", fill=(255, 255, 255),
              font=_fonts()["sect"])
    # small flag stripes under the box
    for i, col in enumerate([(185, 28, 28), (255, 255, 255), (30, 58, 95)]):
        draw.rectangle([x + 10 + i * 62, y + 178, x + 66 + i * 62, y + 186],
                       fill=col, outline=INK, width=1)


def _draw_ship(draw, x, y):
    """Simple cargo ship + waves."""
    draw.polygon([(x + 8, y + 52), (x + 118, y + 52), (x + 104, y + 84),
                  (x + 22, y + 84)], fill=(30, 58, 95), outline=INK, width=2)
    draw.rectangle([x + 26, y + 26, x + 52, y + 52], fill=(185, 28, 28),
                   outline=INK, width=2)
    draw.rectangle([x + 58, y + 34, x + 84, y + 52], fill=(210, 180, 60),
                   outline=INK, width=2)
    draw.rectangle([x + 88, y + 40, x + 104, y + 52], fill=(90, 86, 78),
                   outline=INK, width=2)
    for i in range(3):
        draw.arc([x + i * 40 - 8, y + 88, x + i * 40 + 32, y + 104],
                 0, 180, fill=(3, 105, 161), width=3)


def _draw_cart(draw, x, y):
    """Simple shopping cart with a price tag."""
    draw.polygon([(x + 10, y + 18), (x + 96, y + 18), (x + 84, y + 66),
                  (x + 22, y + 66)], outline=INK, width=3)
    draw.line([(x + 2, y + 18), (x + 10, y + 18)], fill=INK, width=3)
    draw.line([(x + 34, y + 66), (x + 30, y + 84)], fill=INK, width=3)
    draw.line([(x + 76, y + 66), (x + 80, y + 84)], fill=INK, width=3)
    draw.ellipse([x + 24, y + 82, x + 36, y + 94], fill=INK)
    draw.ellipse([x + 74, y + 82, x + 86, y + 94], fill=INK)
    draw.polygon([(x + 62, y + 2), (x + 104, y + 2), (x + 104, y + 30),
                  (x + 62, y + 30)], fill=RED, outline=INK, width=2)
    draw.text((x + 70, y + 8), "-11%", fill=(255, 255, 255),
              font=_fonts()["card_kick"])


def render(path):
    from PIL import Image, ImageDraw

    fonts = _fonts()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    cw = W - 2 * M  # 976

    # ---- masthead ----
    d.line([(M, 16), (W - M, 16)], fill=RULE, width=3)
    title = "THE WORLD TODAY"
    d.text(((W - d.textlength(title, font=fonts["mast"])) / 2, 24), title,
           fill=INK, font=fonts["mast"])
    date_line = "SATURDAY 28 NOVEMBER 2026  ·  35 STORIES  ·  8 REGIONS"
    d.text(((W - d.textlength(date_line, font=fonts["date"])) / 2, 82),
           date_line, fill=GREY, font=fonts["date"])
    d.line([(M, 100), (W - M, 100)], fill=RULE, width=3)
    d.line([(M, 104), (W - M, 104)], fill=RULE, width=1)

    # ---- lead: Taiwan ----
    y = 112
    d.text((M, y), LEAD["kicker"], fill=RED, font=fonts["kick"])
    y += 22
    lead_w = 620
    for line in _wrap(d, LEAD["headline"], fonts["lead"], lead_w):
        d.text((M, y), line, fill=INK, font=fonts["lead"])
        y += 34
    y += 6
    for line in _wrap(d, LEAD["summary"], fonts["lead_body"], lead_w):
        d.text((M, y), line, fill=INK, font=fonts["lead_body"])
        y += 21
    _draw_ballot(d, 692, 122, 1)

    # ---- second row: two cards ----
    d.line([(M, 330), (W - M, 330)], fill=RULE, width=1)
    card_y, card_h = 340, 156
    card_w = (cw - 24) // 2
    for i, item in enumerate(SECOND):
        cx = M + i * (card_w + 24)
        d.rectangle([cx, card_y, cx + card_w, card_y + card_h],
                    fill=CARD_BG, outline=RULE, width=1)
        tx, ty = cx + 14, card_y + 10
        d.text((tx, ty), item["kicker"], fill=RED, font=fonts["card_kick"])
        ty += 20
        for line in _wrap(d, item["headline"], fonts["card_head"], card_w - 140):
            d.text((tx, ty), line, fill=INK, font=fonts["card_head"])
            ty += 23
        ty += 4
        for line in _wrap(d, item["summary"], fonts["card_body"], card_w - 140):
            d.text((tx, ty), line, fill=INK, font=fonts["card_body"])
            ty += 16
        if i == 0:
            _draw_ship(d, cx + card_w - 128, card_y + 46)
        else:
            _draw_cart(d, cx + card_w - 128, card_y + 46)

    # ---- regions ----
    d.line([(M, 506), (W - M, 506)], fill=RULE, width=1)
    col_w = (cw - 24) // 2
    left = REGIONS[:4]
    right = REGIONS[4:]
    for col_i, sections in enumerate((left, right)):
        x = M + col_i * (col_w + 24)
        y = 516
        for title, colour, stories in sections:
            d.rectangle([x, y, x + col_w, y + 23], fill=colour)
            d.text((x + 8, y + 4), title + "  ·  28 NOV", fill=(255, 255, 255),
                   font=fonts["sect"])
            y += 23
            for story in stories:
                line = _fit_one_line(d, "•  " + story, fonts["story"],
                                     col_w - 4)
                d.text((x + 2, y + 3), line, fill=INK, font=fonts["story"])
                y += 19
            y += 7
        if col_i == 1:
            # Day in numbers box fills the rest of the right column.
            d.rectangle([x, y, x + col_w, y + 104], outline=RULE, width=1)
            d.text((x + 8, y + 6), "DAY IN NUMBERS  ·  28 NOV", fill=RED,
                   font=fonts["sect"])
            for j, (big, small) in enumerate(NUMBERS):
                bx = x + 8 + (j % 2) * (col_w // 2)
                by = y + 26 + (j // 2) * 34
                d.text((bx, by), big, fill=INK, font=fonts["num_big"])
                d.text((bx, by + 25), small, fill=GREY, font=fonts["num_small"])

    # ---- footer ----
    d.line([(M, 984), (W - M, 984)], fill=RULE, width=1)
    d.text(((W - d.textlength(FOOTER_SOURCES, font=fonts["foot"])) / 2, 990),
           FOOTER_SOURCES, fill=GREY, font=fonts["foot"])

    img.save(path, format="PNG")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    try:
        render(OUT_PATH)
    except Exception:
        # Pillow or the DejaVu fonts are missing in the sandbox: fall back
        # to the pre-rendered image shipped beside this file.
        bundled = os.path.join(HERE, "entry.png")
        if not os.path.exists(bundled):
            raise
        shutil.copyfile(bundled, OUT_PATH)


if __name__ == "__main__":
    main()
