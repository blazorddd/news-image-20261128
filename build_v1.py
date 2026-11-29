#!/usr/bin/env python3
"""news-image-20261128 v1: classic newspaper front page, like the approved
26 and 27 Nov editions but a fresh layout: lead story with photo, dark
numbers band, second story with photo on the LEFT, three mini stories with
photos, ticker + footer. Real photos, no icons, no emoji, no em dash."""
from PIL import Image, ImageDraw, ImageFont, ImageOps
import os, hashlib

ASSETS = os.path.expanduser("~/workspace/checks/newsimg28_assets")
OUT = os.path.expanduser("~/workspace/newsimg28-entry/entry.png")

W, H = 1024, 1024
PAPER = (253, 253, 248)
INK = (17, 17, 17)
GREY = (90, 90, 90)
DARK = (24, 24, 24)

FB = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
FR = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
FI = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"

def font(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, fnt, width):
    words = text.split()
    lines, cur = [], ""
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

def draw_lines(draw, lines, x, y, fnt, fill=INK, leading=None):
    if leading is None:
        leading = int(fnt.size * 1.28)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y

def photo(path, w, h, centering=(0.5, 0.5)):
    im = Image.open(os.path.join(ASSETS, path)).convert("RGB")
    return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=centering)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
MX = 48
CW = W - 2 * MX

# --- top double rule -------------------------------------------------------
d.rectangle([MX, 24, W - MX, 28], fill=INK)
d.rectangle([MX, 33, W - MX, 35], fill=INK)

# --- masthead --------------------------------------------------------------
size = 62
while True:
    f = font(FB, size)
    if d.textlength("THE WORLD IN ONE DAY", font=f) <= CW:
        break
    size -= 2
mw = d.textlength("THE WORLD IN ONE DAY", font=f)
d.text(((W - mw) / 2, 44), "THE WORLD IN ONE DAY", font=f, fill=INK)
y = 44 + size + 14
d.rectangle([MX, y, W - MX, y + 2], fill=INK)
y += 10

# --- dateline row ----------------------------------------------------------
f_date = font(FR, 16)
d.text((MX, y), "Saturday, 28 November 2026", font=f_date, fill=INK)
t = "make.fun"
d.text(((W - d.textlength(t, font=f_date)) / 2, y), t, font=f_date, fill=INK)
t = "World News"
d.text((W - MX - d.textlength(t, font=f_date), y), t, font=f_date, fill=INK)
y += 26
d.rectangle([MX, y, W - MX, y + 2], fill=INK)
y += 12

# --- lead story: Kunar school blast ---------------------------------------
lead_top = y
f_h1 = font(FB, 40)
f_sub = font(FI, 18)
f_body = font(FR, 14)
head = wrap(d, "School blast in Afghanistan kills 10, injures 110", f_h1, 552)
y = draw_lines(d, head, MX, y, f_h1, leading=46)
y += 4
sub = wrap(d, "Most of the victims were children; officials blame negligence at a mining explosives depot beside the school in Kunar.", f_sub, 552)
y = draw_lines(d, sub, MX, y, f_sub, leading=23)
y += 6
body = ("An explosion at about 10am on Saturday beside a middle school in "
        "Asadabad, capital of Kunar province, killed 10 people and hurt 110, "
        "most of them children. Part of the school collapsed. Officials say "
        "the blast came from a depot storing explosives for mining companies, "
        "and initial findings point to negligence. UNICEF said it was "
        "devastated by reports of the blast, and an investigation is under way.")
col_w = 268
lines = wrap(d, body, f_body, col_w)
half = (len(lines) + 1) // 2
y1 = draw_lines(d, lines[:half], MX, y, f_body, leading=19)
y2 = draw_lines(d, lines[half:], MX + col_w + 16, y, f_body, leading=19)
text_bottom = max(y1, y2)
ph = photo("asadabad.webp", 360, 210)
img.paste(ph, (616, lead_top + 4))
d.rectangle([616, lead_top + 4, 616 + 360, lead_top + 4 + 210], outline=INK, width=1)
cap = font(FI, 12)
d.text((616, lead_top + 4 + 218), "Asadabad, in the Kunar valley.", font=cap, fill=GREY)
y = max(text_bottom, lead_top + 4 + 218 + 16) + 10
d.rectangle([MX, y, W - MX, y + 2], fill=INK)
y += 12
print("lead bottom y =", y)

# --- numbers band ----------------------------------------------------------
band_h = 62
d.rectangle([MX, y, W - MX, y + band_h], fill=DARK)
f_num = font(FB, 26)
f_lab = font(FR, 12)
nums = [
    ("10", "killed in the Kunar blast"),
    ("110", "hurt, most of them children"),
    ("1,246", "drones Russia claims it downed"),
    ("12", "years of Labor rule ended"),
]
cell_w = CW // 4
for i, (n, lab) in enumerate(nums):
    cx = MX + i * cell_w
    nw = d.textlength(n, font=f_num)
    lw = d.textlength(lab, font=f_lab)
    d.text((cx + (cell_w - nw) / 2, y + 6), n, font=f_num, fill=(253, 253, 248))
    d.text((cx + (cell_w - lw) / 2, y + 38), lab, font=f_lab, fill=(200, 200, 200))
y += band_h + 12
d.rectangle([MX, y, W - MX, y + 2], fill=INK)
y += 12
print("numbers bottom y =", y)

# --- second story: Taiwan elections, photo on the LEFT ---------------------
story2_top = y
f_h2 = font(FB, 30)
f_sub2 = font(FI, 17)
f_body2 = font(FR, 13)
TX = MX + 336
TW = W - MX - TX
ph2 = photo("taipei.png", 320, 180)
img.paste(ph2, (MX, story2_top + 4))
d.rectangle([MX, story2_top + 4, MX + 320, story2_top + 4 + 180], outline=INK, width=1)
d.text((MX, story2_top + 4 + 188), "Taipei 101, Taipei.", font=cap, fill=GREY)
yy = story2_top
head2 = wrap(d, "Taiwan votes: ruling party doubles its seats", f_h2, TW)
yy = draw_lines(d, head2, TX, yy, f_h2, leading=35)
yy += 2
sub2 = wrap(d, "The KMT keeps Taipei as Chiang Wan-an wins a second term; voters back nuclear power in a referendum.", f_sub2, TW)
yy = draw_lines(d, sub2, TX, yy, f_sub2, leading=22)
yy += 6
body2 = ("The KMT won 11 of 22 mayoral posts, the DPP 10 and an independent "
         "one, with the DPP doubling its 2022 tally and taking Taichung after "
         "eight years of KMT rule. In Taipei, Chiang Wan-an took 53.7 percent "
         "to beat Puma Shen, who conceded on Saturday evening. Voters also "
         "approved dropping the nuclear-free homeland policy, 7.43 million to "
         "4.56 million, as China sent 33 warplanes and 8 warships around the "
         "island.")
col_w2 = (TW - 16) // 2
lines2 = wrap(d, body2, f_body2, col_w2)
half2 = (len(lines2) + 1) // 2
y1 = draw_lines(d, lines2[:half2], TX, yy, f_body2, leading=18)
y2 = draw_lines(d, lines2[half2:], TX + col_w2 + 16, yy, f_body2, leading=18)
text_bottom2 = max(y1, y2)
y = max(text_bottom2, story2_top + 4 + 188 + 16) + 8
d.rectangle([MX, y, W - MX, y + 2], fill=INK)
y += 12
print("story2 bottom y =", y)

# --- third row: three mini stories -----------------------------------------
f_h3 = font(FB, 19)
f_body3 = font(FR, 12)
cols = [
    ("melbourne.jpg", (0.5, 0.5), "Labor swept out in Victoria",
     "The Liberal-National Coalition won a majority, ending 12 years of Labor rule. Jess Wilson, 36, becomes the state's first elected female premier; outgoing premier Ben Carroll lost his own seat.",
     "Parliament House, Melbourne."),
    ("riyadh.jpg", (0.5, 0.5), "Missile aimed at Riyadh intercepted",
     "Saudi air defences destroyed a Houthi cruise missile aimed at the capital on Saturday, the third weapon type fired at the kingdom in 72 hours. The Houthis claim strikes on the airport and energy sites.",
     "Riyadh skyline."),
    ("moscow.jpg", (0.5, 0.4), "Record drone night over Russia",
     "Moscow claims it shot down 1,246 Ukrainian drones overnight, most headed for the capital. Kyiv says Russia launched 162 drones and proposes a Black Sea ceasefire for grain exports.",
     "Moscow at night."),
]
col_w3 = 296
gap3 = 20
row_top = y
row_bottom = y
for i, (fn, center, htxt, btxt, captxt) in enumerate(cols):
    x = MX + i * (col_w3 + gap3)
    ph3 = photo(fn, col_w3, 90, centering=center)
    img.paste(ph3, (x, row_top))
    d.rectangle([x, row_top, x + col_w3, row_top + 90], outline=INK, width=1)
    yy = row_top + 98
    hl = wrap(d, htxt, f_h3, col_w3)
    yy = draw_lines(d, hl, x, yy, f_h3, leading=23)
    yy += 2
    bl = wrap(d, btxt, f_body3, col_w3)
    yy = draw_lines(d, bl, x, yy, f_body3, leading=16)
    yy += 2
    d.text((x, yy), captxt, font=cap, fill=GREY)
    yy += 16
    row_bottom = max(row_bottom, yy)
y = row_bottom + 10
print("third row bottom y =", y)

# --- ticker ----------------------------------------------------------------
f_tick = font(FR, 14)
f_tick_b = font(FB, 14)
tick = ("Macy's 100th parade holds its do-over after the storm \u00b7 Israeli "
        "strike kills two MSF staff in Gaza \u00b7 UN warns hunger will worsen "
        "in 16 hotspots \u00b7 Spain votes Sunday in a snap election")
label = "ALSO TODAY: "
lw = d.textlength(label, font=f_tick_b)
tl = wrap(d, tick, f_tick, CW - lw)
yy = y
for j, ln in enumerate(tl):
    if j == 0:
        d.text((MX, yy), label, font=f_tick_b, fill=INK)
        d.text((MX + lw, yy), ln, font=f_tick, fill=INK)
    else:
        d.text((MX, yy), ln, font=f_tick, fill=INK)
    yy += 19
y = yy + 4
d.rectangle([MX, y, W - MX, y + 1], fill=INK)
y += 8

# --- footer ----------------------------------------------------------------
f_foot = font(FR, 12)
d.text((MX, y), "All events of Saturday, 28 November 2026", font=f_foot, fill=GREY)
t = "Sources: Reuters, AP, AFP, RFE/RL, Anadolu"
d.text((W - MX - d.textlength(t, font=f_foot), y), t, font=f_foot, fill=GREY)
print("footer y =", y, "| canvas H =", H)

img.save(OUT, optimize=True)
b = open(OUT, "rb").read()
print("size:", len(b), "bytes; sha256:", hashlib.sha256(b).hexdigest())
print("saved", OUT)
