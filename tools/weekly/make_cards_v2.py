"""Three eye-catching card styles per Aliyah, English and Afrikaans.

usage: python3 -I make_cards_v2.py OUTDIR REPO WEEK.json CARDTEXT.json
env:   CHANUKAH_DAY1=YYYY-MM-DD   first day of Chanukah (adds the menorah style and the Chanukah tag)
       ROSH_CHODESH=YYYY-MM-DD,YYYY-MM-DD   dates to tag as Rosh Chodesh

style 1  bold statement: closing line in huge block letters on a strong colour
style 2  the question: one question to the reader, key word highlighted (Telegram card)
style 3  menorah: candles for the night, hook in serif (only during Chanukah)
Each Aliyah (1-7) gets its own colour set, so the week looks different every day.
"""
import sys, os, json, glob, datetime
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1350
G = "/usr/share/fonts/truetype/google-fonts/"
ANTON = glob.glob(G + "ofl/anton/*.ttf")[0]
ARCH = glob.glob(G + "ofl/archivoblack/*.ttf")[0]
POP_B, POP_M = G + "Poppins-Bold.ttf", G + "Poppins-Medium.ttf"
LORA, LORA_I = G + "Lora-Variable.ttf", G + "Lora-Italic-Variable.ttf"
OUT, REPO, WEEK, TXT = sys.argv[1:5]
PHOTO = Image.open(REPO + "/assets/photo/tallit-cutout.png").convert("RGBA")
# the week data may name its own photo (`photo`: "x.webp" on the site, "x-cutout.png" here)
_wp = json.load(open(sys.argv[3]))[0].get("photo")
if _wp: PHOTO = Image.open(REPO + "/assets/photo/" + _wp.replace(".webp", "-cutout.png")).convert("RGBA")
LOGO = Image.open(REPO + "/assets/logo.png").convert("RGBA")
CH1 = os.environ.get("CHANUKAH_DAY1")
RC = set(filter(None, os.environ.get("ROSH_CHODESH", "").split(",")))

ORD = {"en": ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th"], "af": ["1ste", "2de", "3de", "4de", "5de", "6de", "7de"]}
DAYN = {"en": ["SUNDAY", "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SHABBAT"],
        "af": ["SONDAG", "MAANDAG", "DINSDAG", "WOENSDAG", "DONDERDAG", "VRYDAG", "SHABBAT"]}
L10N = {"en": {"day": "DAY", "read": "READ TODAY’S ALIYAH", "rc": "ROSH CHODESH"},
        "af": {"day": "DAG", "read": "LEES VANDAG SE ALIYAH", "rc": "ROSH CHODESH"}}

# colour sets per Aliyah: (style 1 top, bottom, accent), (style 2 paper, highlight), (style 3 top, bottom)
PAL = {
 1: ((176, 18, 26), (96, 8, 14), (242, 193, 78), (246, 240, 230), (199, 12, 15), (14, 18, 38), (5, 6, 14)),
 2: ((14, 104, 110), (5, 52, 58), (246, 196, 82), (232, 243, 239), (14, 124, 123), (42, 15, 46), (11, 4, 13)),
 3: ((30, 66, 156), (12, 30, 82), (255, 209, 102), (233, 238, 248), (29, 78, 216), (6, 38, 43), (2, 12, 14)),
 4: ((200, 86, 26), (118, 44, 10), (255, 232, 194), (251, 238, 228), (217, 72, 15), (46, 11, 18), (12, 3, 5)),
 5: ((31, 110, 60), (11, 56, 28), (244, 200, 90), (238, 243, 230), (47, 125, 50), (26, 20, 70), (7, 5, 26)),
 6: ((96, 44, 140), (44, 16, 70), (246, 196, 69), (240, 234, 247), (107, 47, 163), (11, 36, 24), (3, 11, 7)),
 7: ((44, 44, 46), (14, 14, 16), (226, 180, 92), (250, 246, 238), (161, 98, 7), (32, 24, 8), (6, 4, 2)),
}
INK = (24, 22, 22)

def F(path, size, var=None):
    f = ImageFont.truetype(path, size)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f

def tracked(d, xy, text, f, fill, track=0, anchor="l"):
    x, y = xy
    total = sum(f.getlength(c) for c in text) + track * (len(text) - 1)
    if anchor == "c": x -= total / 2
    if anchor == "r": x -= total
    for c in text:
        d.text((x, y), c, font=f, fill=fill); x += f.getlength(c) + track
    return total

def twidth(text, f, track):
    return sum(f.getlength(c) for c in text) + track * (len(text) - 1)

def wrap(text, f, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if f.getlength(t) <= width or not cur: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def fit(text, path, width, max_h, start, lh=1.08, minsize=40, var=None):
    s = start
    while True:
        f = F(path, s, var); lines = wrap(text, f, width)
        if (len(lines) * s * lh <= max_h and all(f.getlength(l) <= width for l in lines)) or s <= minsize:
            return f, lines, s
        s -= 4

def photo(im, h, x_right=None, x_left=None, bottom=H, shadow=True):
    p = PHOTO.resize((int(PHOTO.width * h / PHOTO.height), h), Image.LANCZOS)
    x = (x_right - p.width) if x_right is not None else x_left
    y = bottom - p.height
    if shadow:
        s = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sh = Image.new("RGBA", p.size, (0, 0, 0, 255)); sh.putalpha(p.split()[3].point(lambda v: int(v * 0.45)))
        s.paste(sh, (x + 14, y + 10), sh)
        im.alpha_composite(s.filter(ImageFilter.GaussianBlur(18)))
    im.alpha_composite(p, (x, y))

def logo(im, w, xy, white=False):
    l = LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS)
    if white:
        wl = Image.new("RGBA", l.size, (255, 255, 255, 255)); wl.putalpha(l.split()[3]); l = wl
    im.alpha_composite(l, xy)

def vgrad(c1, c2):
    g = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(g)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,))
    return g

def tag(a, L):
    parts = []
    if CH1:
        n = (datetime.date.fromisoformat(a["date"]) - datetime.date.fromisoformat(CH1)).days + 1
        if 1 <= n <= 8: parts.append(f"CHANUKAH · {L10N[L]['day']} {n}")
    if a["date"] in RC: parts.append(L10N[L]["rc"])
    return "  ·  ".join(parts)

def chanukah_night(a):
    if not CH1: return 0
    n = (datetime.date.fromisoformat(a["date"]) - datetime.date.fromisoformat(CH1)).days + 1
    return n if 1 <= n <= 8 else 0

# ---------- style 1: bold statement ----------
def style1(a, L, t, P):
    im = vgrad(P[0], P[1])
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((-300, -400, 900, 600), fill=(255, 255, 255, 40))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(160)))
    d = ImageDraw.Draw(im); acc = P[2]
    tracked(d, (80, 86), f"PARASHAT {a['parashah'].upper()}  ·  {ORD[L][a['aliyah']-1].upper()} ALIYAH", F(POP_B, 26), (255, 240, 232), 4)
    tg = tag(a, L)
    y_pill = 140 if tg else 0
    if tg:
        pf = F(POP_B, 22); tw = twidth(tg, pf, 3)
        d.rounded_rectangle((80, 140, 80 + tw + 40, 188), 24, fill=acc)
        tracked(d, (100, 150), tg, pf, P[1], 3)
    top = 230 if tg else 190
    fb, lb, sb = fit(t["big"].upper(), ANTON, 920, 470, 190, minsize=90)
    y = top
    for ln in lb: d.text((76, y), ln, font=fb, fill="white"); y += int(sb * 1.06)
    y += 34
    fs, ls, ss = fit(t["small"].upper(), ANTON, 920, 860 - y, 100, minsize=56)
    for ln in ls: d.text((76, y), ln, font=fs, fill=acc); y += int(ss * 1.08)
    photo(im, 470, x_right=W + 20)
    d = ImageDraw.Draw(im)
    logo(im, 190, (80, 1010), white=True)
    tracked(d, (80, 1200), a["ref"].upper(), F(POP_B, 30), (255, 255, 255), 3)
    tracked(d, (80, 1250), "THEWAYDERECH.CO.ZA", F(POP_M, 24), (255, 225, 210), 3)
    return im

# ---------- style 2: the question ----------
def style2(a, L, t, P):
    paper, hi = P[3], P[4]
    im = Image.new("RGBA", (W, H), paper + (255,)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 16), fill=hi)
    lab = f"{DAYN[L][a['aliyah']-1]}  ·  PARASHAT {a['parashah'].upper()}  ·  ALIYAH {a['aliyah']}"
    tracked(d, (80, 76), lab, F(POP_B, 26), hi, 4)
    tg = tag(a, L)
    if tg: tracked(d, (80, 116), tg, F(POP_M, 22), (110, 104, 100), 3)
    x0, top, bottom = 76, 175, 760
    s = 100
    while True:
        f = F(ARCH, s); lh = int(s * 1.19)
        ql = wrap(t["q"], f, 930); hl = wrap(t["qh"], f, 900)
        if (len(ql) + len(hl)) * lh <= bottom - top or s <= 56: break
        s -= 4
    y = top
    for ln in ql: d.text((x0, y), ln, font=f, fill=INK); y += lh
    for ln in hl:
        hw = f.getlength(ln)
        d.rectangle((x0 - 12, y + int(s * .14), x0 + hw + 18, y + lh + 6), fill=hi)
        d.text((x0, y), ln, font=f, fill="white"); y += lh
    wide = PHOTO.width > PHOTO.height  # landscape photo: smaller, so the text on the right stays clear
    photo(im, 460 if wide else 530, x_left=-40, shadow=False)
    d = ImageDraw.Draw(im); rx = W - 80
    sf = F(POP_B, 30)
    side = t["side"].upper(); lines = wrap(side, sf, 360 if wide else 470)
    sy = 1000 - (len(lines) - 1) * 40
    for ln in lines: tracked(d, (rx, sy), ln, sf, INK, 2, "r"); sy += 40
    tracked(d, (rx, sy + 6), t["sref"], F(LORA_I, 34, "Italic"), (95, 90, 88), 0, "r")
    d.line((rx - 340, 1118, rx, 1118), fill=hi, width=4)
    tracked(d, (rx, 1144), L10N[L]["read"], F(POP_B, 28), hi, 3, "r")
    tracked(d, (rx, 1190), "thewayderech.co.za", F(POP_M, 28), INK, 1, "r")
    return im

# ---------- style 3: menorah ----------
def style3(a, L, t, P, night):
    im = vgrad(P[5], P[6])
    cx, base = W // 2, 370
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((cx - 420, 0, cx + 420, 560), fill=(255, 170, 60, 50 + 5 * night))
    # (glow centred on the menorah)
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
    d = ImageDraw.Draw(im); gold = (226, 180, 92)
    xs = [cx - 360 + i * 90 for i in range(4)] + [cx + 90 + i * 90 for i in range(4)]
    d.rectangle((cx - 380, base, cx + 380, base + 10), fill=gold)
    d.rectangle((cx - 6, base, cx + 6, base + 170), fill=gold)
    d.polygon([(cx - 90, base + 210), (cx + 90, base + 210), (cx + 30, base + 170), (cx - 30, base + 170)], fill=gold)
    tops = {}
    for x in xs:
        d.rectangle((x - 9, base - 120, x + 9, base), fill=(236, 226, 205)); tops[x] = base - 120
    d.rectangle((cx - 9, base - 190, cx + 9, base), fill=(236, 226, 205)); tops[cx] = base - 190
    lit = [cx] + xs[::-1][:night]  # lights are added from the right
    fl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fl)
    for x in lit: fd.ellipse((x - 60, tops[x] - 110, x + 60, tops[x] + 10), fill=(255, 150, 40, 150))
    im.alpha_composite(fl.filter(ImageFilter.GaussianBlur(28)))
    d = ImageDraw.Draw(im)
    for x in lit:
        tp = tops[x]
        d.ellipse((x - 14, tp - 52, x + 14, tp - 4), fill=(255, 196, 70)); d.ellipse((x - 7, tp - 34, x + 7, tp - 8), fill=(255, 250, 220))
    tracked(d, (cx, 618), tag(a, L), F(POP_B, 26), gold, 6, "c")
    f, lines, s = fit(a[L]["hook"], LORA, 900, 270, 56, lh=1.28, minsize=36, var="Bold")
    y = 676
    for ln in lines: tracked(d, (cx, y), ln, f, (255, 255, 255), 0, "c"); y += int(s * 1.28)
    sub = f"Parashat {a['parashah']}  ·  {ORD[L][a['aliyah']-1]} Aliyah  ·  {a['ref']}"
    tracked(d, (cx, y + 12), sub, F(LORA_I, 30, "Italic"), (214, 200, 170), 0, "c")
    photo(im, 320, x_right=W - 40)
    d = ImageDraw.Draw(im)
    logo(im, 130, (60, 1160))
    tracked(d, (210, 1255), "THEWAYDERECH.CO.ZA", F(POP_M, 22), (190, 178, 150), 3)
    return im

week = json.load(open(WEEK)); txt = json.load(open(TXT))
for a in week:
    n = a["aliyah"]; P = PAL[n]
    for L in ("en", "af"):
        t = txt[str(n)][L]; suf = "-af" if L == "af" else ""
        base = f"{OUT}/{a['parashah'].lower().replace('’','')}-aliyah-{n}"
        style1(a, L, t, P).convert("RGB").save(f"{base}-bold{suf}.jpg", quality=92)
        style2(a, L, t, P).convert("RGB").save(f"{base}-question{suf}.jpg", quality=92)
        night = chanukah_night(a)
        if night: style3(a, L, t, P, night).convert("RGB").save(f"{base}-menorah{suf}.jpg", quality=92)
    print("aliyah", n)
