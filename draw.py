#!/usr/bin/env python3
"""Render the news-image-20261127 entry: one newspaper front page that sums
up the world news of Friday 27 November 2026.

Run locally with Pillow available:

    python3 draw.py

It writes assets/entry.png (1024 x 1024). The shipped entry program,
main.py, only copies that file into place; this renderer is the tool that
produced it. Every headline below was reported by Reuters on 27 Nov 2026.

The layout uses fixed vertical slots, sized so the whole page always fits
the 1024 px canvas: strip, masthead, date bar, lead story, a two-by-two
story grid, a briefs band and nothing past the bottom margin.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- palette
W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (22, 22, 24)
MUTED = (96, 92, 84)
RULE = (22, 22, 24)
ACCENT = (164, 28, 32)      # deep newsroom red
NAVY = (24, 48, 84)
GOLD = (176, 128, 32)
PANEL_DARK = (30, 34, 44)
WHITE = (250, 248, 243)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SERIF_BOLD = str(FONT_DIR / "DejaVuSerif-Bold.ttf")
SERIF = str(FONT_DIR / "DejaVuSerif.ttf")
SERIF_ITALIC = str(FONT_DIR / "DejaVuSerif-Italic.ttf")
SANS_BOLD = str(FONT_DIR / "DejaVuSans-Bold.ttf")
SANS_COND = str(FONT_DIR / "DejaVuSansCondensed.ttf")
SANS_COND_BOLD = str(FONT_DIR / "DejaVuSansCondensed-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap(draw, s, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, xy, s, fnt, fill, max_w, leading):
    x, y = xy
    for line in wrap(draw, s, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def kicker(draw, x, y, label, color=ACCENT):
    f = font(SANS_BOLD, 20)
    draw.text((x, y), label.upper(), font=f, fill=color)


# ---------------------------------------------------------------- artwork
def draw_lead_art(draw, box):
    """Night panel for the lead story: two flag poles and a striped border
    barrier, drawn as flat shapes that stay inside the box."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=PANEL_DARK)
    import random
    rng = random.Random(27)
    for _ in range(40):
        sx = rng.randint(x0 + 8, x1 - 8)
        sy = rng.randint(y0 + 6, y0 + 44)
        r = rng.choice([1, 1, 2])
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(210, 214, 224))
    gy = y1 - 30                                # ground line
    draw.rectangle([x0, gy, x1, y1], fill=(44, 50, 62))
    top = gy - 62                               # pole height fits the box
    for px, col in ((x0 + 52, ACCENT), (x1 - 96, (28, 110, 62))):
        draw.line([px, gy, px, top], fill=(200, 200, 205), width=4)
        draw.polygon([(px, top), (px + 40, top + 13), (px, top + 26)],
                     fill=col)
    mid = (x0 + x1) // 2                        # barrier arm
    draw.rectangle([mid - 104, gy - 26, mid + 104, gy - 15], fill=GOLD)
    for i in range(-96, 97, 26):
        draw.polygon([(mid + i, gy - 26), (mid + i + 12, gy - 26),
                      (mid + i + 6, gy - 15), (mid + i - 6, gy - 15)],
                     fill=PANEL_DARK)
    f = font(SANS_COND, 16)
    draw.text((x0 + 10, y1 - 24), "Baghdad retakes its border crossings",
              font=f, fill=(198, 202, 210))


# ---------------------------------------------------------------- stories
LEAD_HEAD = "Trump backs Iraq PM's crackdown on armed factions"
LEAD_DECK = ("Baghdad shuts border crossings with Iran and Syria as the "
             "prime minister asserts state control over powerful militias.")
LEAD_BODY = ("US President Donald Trump on Friday backed the Iraqi "
             "leader's drive to rein in armed groups that have amassed "
             "power, putting Baghdad in direct confrontation with Iran's "
             "militia allies and a push to stop oil smuggling.")

STORIES = [
    ("Space · Washington",
     "Musk plans a million satellites for data centres in orbit",
     "Elon Musk's SpaceX aims to put a million satellites in space to "
     "host data centres for the AI age."),
    ("Trade · Hanoi",
     "Pacific bloc opens talks with UAE, Indonesia, Philippines",
     "CPTPP members agreed in Hanoi to start accession negotiations "
     "with the three countries."),
    ("War at sea · Mediterranean",
     "Russian flotilla turns back after drones sink a warship",
     "A convoy carrying military vehicles to Libya turned around after "
     "Ukrainian sea drones sank a Russian corvette at Benghazi."),
    ("Migration · Canary Islands",
     "Eight dead on migrant boat as arrivals hit a record",
     "At least eight people were found dead on a boat carrying about "
     "100 near Spain's Canary Islands, as daily arrivals broke records."),
]

BRIEFS = [
    ("INDIA", "Police rescue 164 Indonesians and Malaysians forced into "
              "cyber-fraud work near Delhi."),
    ("NIGERIA", "Armed men kill 17 villagers in Plateau State, a region "
                "scarred by communal violence."),
    ("UNITED STATES", "Thanksgiving storm knocks out power and disrupts "
                      "flights on the East Coast."),
]


# ---------------------------------------------------------------- layout
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 44                      # page margin
    right = W - M

    # ---- top strip (y 18-46) ------------------------------------------
    f_small = font(SANS_COND_BOLD, 19)
    d.text((M, 18), "ONE DAY · ONE IMAGE · THE WORLD'S NEWS",
           font=f_small, fill=MUTED)
    src = "SOURCES: REUTERS"
    d.text((right - text_w(d, src, f_small), 18), src, font=f_small,
           fill=MUTED)
    d.line([M, 48, right, 48], fill=RULE, width=3)

    # ---- masthead (y 58-138) ------------------------------------------
    f_mast = font(SERIF_BOLD, 82)
    title = "The World Today"
    d.text(((W - text_w(d, title, f_mast)) / 2, 56), title, font=f_mast,
           fill=INK)
    d.line([M, 148, right, 148], fill=RULE, width=2)

    # ---- date bar (y 158-200) -----------------------------------------
    d.rectangle([M, 158, right, 200], fill=INK)
    f_date = font(SANS_BOLD, 28)
    date_s = "FRIDAY, 27 NOVEMBER 2026"
    d.text(((W - text_w(d, date_s, f_date)) / 2, 165), date_s, font=f_date,
           fill=WHITE)

    # ---- lead story ----------------------------------------------------
    kicker(d, M, 216, "Lead story · Middle East — Baghdad")
    f_lead = font(SERIF_BOLD, 44)
    draw_wrapped(d, (M, 244), LEAD_HEAD, f_lead, INK, right - M, 51)
    f_deck = font(SERIF_ITALIC, 22)
    draw_wrapped(d, (M, 352), LEAD_DECK, f_deck, (52, 50, 46), right - M,
                 27)
    art = (M, 412, M + 400, 526)
    draw_lead_art(d, art)
    f_body = font(SERIF, 20)
    draw_wrapped(d, (M + 424, 414), LEAD_BODY, f_body, INK,
                 right - M - 424, 26)
    d.line([M, 542, right, 542], fill=RULE, width=2)

    # ---- two-by-two story grid ----------------------------------------
    col_w = (right - M - 28) // 2
    f_head = font(SERIF_BOLD, 25)
    f_txt = font(SERIF, 18)
    for r_i, row_top in ((0, 558), (1, 726)):
        for c_i, (kick, head, body) in enumerate(STORIES[r_i * 2:(r_i + 1) * 2]):
            x = M + c_i * (col_w + 28)
            kicker(d, x, row_top, kick, color=NAVY if c_i else ACCENT)
            draw_wrapped(d, (x, row_top + 28), head, f_head, INK, col_w,
                         30)
            draw_wrapped(d, (x, row_top + 92), body, f_txt, (40, 40, 42),
                         col_w, 22)
    d.line([M, 712, right, 712], fill=(178, 170, 156), width=1)

    # ---- briefs band ----------------------------------------------------
    d.rectangle([M, 884, right, 918], fill=ACCENT)
    f_band = font(SANS_BOLD, 21)
    d.text((M + 14, 890), "ALSO IN THE NEWS", font=f_band, fill=WHITE)
    bw = (right - M - 2 * 24) // 3
    f_bk = font(SANS_BOLD, 17)
    f_bt = font(SERIF, 16)
    for i, (place, txt) in enumerate(BRIEFS):
        x = M + i * (bw + 24)
        d.text((x, 928), place, font=f_bk, fill=ACCENT)
        draw_wrapped(d, (x, 950), txt, f_bt, INK, bw, 20)

    out = Path(__file__).resolve().parent / "assets" / "entry.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, format="PNG", optimize=True)
    print("wrote", out, out.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
