"""Sabah Piyasa Gazetesi: JSON -> 3 sayfa eski gazete tarzı PNG.
Kullanım: python3 -I gazete.py veri.json cikti_klasoru
"""
import json, sys, os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

D = json.load(open(sys.argv[1], encoding="utf-8"))
OUTDIR = sys.argv[2]
os.makedirs(OUTDIR, exist_ok=True)

W = 1080; S = 2
LIB = "/usr/share/fonts/truetype/liberation/LiberationSerif-"
CAL = "/usr/share/fonts/truetype/crosextra/Caladea-"
FONTS = {"r": LIB+"Regular.ttf", "b": LIB+"Bold.ttf", "i": LIB+"Italic.ttf", "bi": LIB+"BoldItalic.ttf",
         "cr": CAL+"Regular.ttf", "cb": CAL+"Bold.ttf", "ci": CAL+"Italic.ttf"}
_fc = {}
def F(k, size):
    key = (k, size)
    if key not in _fc: _fc[key] = ImageFont.truetype(FONTS[k], int(size*S))
    return _fc[key]

PAPER = (242, 233, 212); INK = (38, 30, 24); SOFT = (92, 78, 64); FAINT = (150, 134, 112)
RED = (158, 44, 38); GREEN = (46, 98, 52); BOX = (234, 223, 198)

def up(s):
    return s.replace("i", "İ").replace("ı", "I").upper()

def fmt(v, dec):
    s = f"{v:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")
def pct(v):
    return "%" + fmt(abs(v), 2)

class Page:
    def __init__(self, maxh=4000):
        self.img = Image.new("RGB", (W*S, maxh*S), PAPER)
        self.d = ImageDraw.Draw(self.img)
        self.y = 0
    def T(self, x, y, s, f, c=INK, anchor="la"):
        self.d.text((x*S, y*S), s, font=f, fill=c, anchor=anchor)
    def tw(self, s, f): return self.d.textlength(s, font=f)/S
    def line(self, x1, y1, x2, y2, c=INK, w=1):
        self.d.line([(x1*S, y1*S), (x2*S, y2*S)], fill=c, width=max(1, int(w*S)))
    def rect(self, x, y, w, h, outline=None, fill=None, width=1):
        self.d.rectangle([x*S, y*S, (x+w)*S, (y+h)*S], outline=outline, fill=fill, width=int(width*S))
    def wrap(self, text, f, maxw):
        words = text.split(); lines = []; cur = ""
        for wd in words:
            t = (cur + " " + wd).strip()
            if self.tw(t, f) > maxw and cur: lines.append(cur); cur = wd
            else: cur = t
        if cur: lines.append(cur)
        return lines
    def tri(self, x, y, size, up, col):
        pts = [(x, y+size), (x+size, y+size), (x+size/2, y)] if up else [(x, y), (x+size, y), (x+size/2, y+size)]
        self.d.polygon([(a*S, b*S) for a, b in pts], fill=col)

M = 54

def masthead(p, page_no, total, section_title):
    y = 40
    p.line(M, y, W-M, y, INK, 3); p.line(M, y+7, W-M, y+7, INK, 1)
    y += 22
    f = F("b", 84)
    p.T(W/2, y, D["gazete_adi"], f, INK, "ma")
    y += 100
    p.line(M, y, W-M, y, INK, 1)
    y += 10
    fs = F("i", 25)
    p.T(M, y, D["tarih"], fs, SOFT)
    p.T(W/2, y, D["alt_baslik"], F("r", 25), SOFT, "ma")
    p.T(W-M, y, f"Sayfa {page_no}/{total}", fs, SOFT, "ra")
    y += 38
    p.line(M, y, W-M, y, INK, 1); p.line(M, y+7, W-M, y+7, INK, 3)
    y += 34
    # bölüm başlığı: süslü
    fh = F("b", 50)
    p.T(W/2, y, up(section_title), fh, INK, "ma")
    tw = p.tw(up(section_title), fh)
    cy = y + 30
    for side in (-1, 1):
        x0 = W/2 + side*(tw/2 + 24); x1 = M if side < 0 else W-M
        p.line(min(x0, x1), cy-4, max(x0, x1), cy-4, INK, 1.2)
        p.line(min(x0, x1), cy+4, max(x0, x1), cy+4, INK, 1.2)
    p.y = y + 80

def hatch_layer(w, h, spacing=7):
    lay = Image.new("L", (w, h), 0); dd = ImageDraw.Draw(lay)
    for k in range(-h, w, int(spacing*S)):
        dd.line([(k, h), (k+h, 0)], fill=255, width=max(1, int(1.1*S)))
    return lay

def chart(p, x, y, w, h, series, labels, dec, big=True):
    # çizim alanı
    padL, padR, padT, padB = 8, (118 if big else 96), 14, 40
    cx0, cy0, cx1, cy1 = x+padL, y+padT, x+w-padR, y+h-padB
    lo, hi = min(series), max(series); span = (hi-lo) or 1
    lo2, hi2 = lo - span*0.08, hi + span*0.08
    n = len(series)
    def px(i): return cx0 + (cx1-cx0)*i/(n-1)
    def py(v): return cy1 - (cy1-cy0)*(v-lo2)/(hi2-lo2)
    # ızgara (noktalı)
    fl = F("r", 21 if big else 19)
    for k in range(4):
        gy = cy0 + (cy1-cy0)*k/3
        xx = cx0
        while xx < cx1:
            p.line(xx, gy, min(xx+3, cx1), gy, FAINT, 0.8); xx += 9
    # eksen
    p.line(cx0, cy1, cx1, cy1, INK, 1.4)
    p.line(cx1, cy0, cx1, cy1, INK, 1.4)
    # tarama dolgusu
    pts = [(px(i)*S, py(v)*S) for i, v in enumerate(series)]
    mask = Image.new("L", p.img.size, 0); md = ImageDraw.Draw(mask)
    md.polygon(pts + [(cx1*S, cy1*S), (cx0*S, cy1*S)], fill=255)
    bx0, by0, bx1, by1 = int(cx0*S), int(cy0*S), int(cx1*S), int(cy1*S)
    hl = hatch_layer(bx1-bx0, by1-by0)
    full = Image.new("L", p.img.size, 0); full.paste(hl, (bx0, by0))
    m2 = ImageChops.multiply(mask, full).point(lambda v: int(v*0.55))
    p.img.paste(Image.new("RGB", p.img.size, SOFT), (0, 0), m2)
    # çizgi
    p.d.line(pts, fill=INK, width=int(3.2*S if big else 2.6*S), joint="curve")
    # son nokta
    lx, ly = pts[-1]; r = 7*S
    p.d.ellipse([lx-r, ly-r, lx+r, ly+r], fill=PAPER, outline=INK, width=int(2.5*S))
    # sağ eksen: en yüksek / en düşük / son
    for v, lab in ((hi, "en yüksek"), (lo, "en düşük")):
        yy = py(v)
        p.line(cx1, yy, cx1+8, yy, INK, 1.2)
        p.T(cx1+12, yy-12, fmt(v, dec), fl, SOFT)
    # alt tarih etiketleri
    for i in (0, n//2, n-1):
        a = "la" if i == 0 else ("ra" if i == n-1 else "ma")
        p.T(px(i), cy1+8, labels[i], fl, SOFT, a)

def change_text(p, x, y, v, size, label=None):
    col = GREEN if v > 0 else RED if v < 0 else SOFT
    f = F("b", size)
    if v != 0:
        p.tri(x, y+size*0.2, size*0.62, v > 0, col); x2 = x + size*0.62 + 10
    else:
        x2 = x
    s = pct(v) if v != 0 else "değişmedi"
    p.T(x2, y, s, f, col)
    end = x2 + p.tw(s, f)
    if label:
        fl = F("i", int(size*0.78))
        p.T(end+12, y+size*0.12, label, fl, SOFT)
        end = end + 12 + p.tw(label, fl)
    return end

def asset_block(p, x, y, w, a, big):
    s = a["seri"]; dec = a["ondalik"]
    last, prev, first = s[-1], s[-2], s[0]
    day = (last/prev - 1)*100; month = (last/first - 1)*100
    # isim
    p.T(x, y, a["ad"], F("b", 27 if big else 24), INK)
    y += 38 if big else 34
    vf = F("b", 70 if big else 50)
    val = (a.get("on_ek", "") + fmt(last, dec))
    p.T(x, y, val, vf, INK)
    vx = x + p.tw(val, vf)
    if a.get("birim"):
        p.T(vx+10, y + (70 if big else 50)*0.42, a["birim"], F("i", 28 if big else 23), SOFT)
    y += (82 if big else 60)
    end = change_text(p, x, y, day, 30 if big else 26, "günlük")
    if big:
        change_text(p, end + 34, y, month, 30, "1 ayda")
        y += 44
    else:
        y += 36
        change_text(p, x, y, month, 24, "1 ayda")
        y += 36
    ch = 300 if big else 230
    chart(p, x, y+6, w, ch, s, a["etiketler"], a.get("eksen_ondalik", dec), big)
    return y + 6 + ch

def note(p, text, title=None):
    x, w = M, W-2*M
    f = F("i", 30)
    lines = p.wrap(text, f, w-56)
    h = len(lines)*40 + 36 + (44 if title else 0)
    p.rect(x, p.y, w, h, outline=INK, fill=BOX, width=1.5)
    p.rect(x+6, p.y+6, w-12, h-12, outline=FAINT, width=1)
    yy = p.y + 20
    if title:
        p.T(x+28, yy, title, F("b", 26), INK); yy += 44
    for i, l in enumerate(lines): p.T(x+28, yy + i*40, l, f, INK)
    p.y += h + 34

def news(p, title, items, calendar_title=None, calendar=None):
    x, w = M, W-2*M
    fh = F("b", 36)
    p.T(x, p.y, title, fh, INK)
    p.line(x, p.y+48, x+w, p.y+48, INK, 2); p.line(x, p.y+54, x+w, p.y+54, INK, 0.8)
    p.y += 72
    fb = F("r", 30)
    for it in items:
        lines = p.wrap(it, fb, w-40)
        # süs: küçük kare
        p.rect(x+2, p.y+12, 11, 11, fill=INK)
        for i, l in enumerate(lines): p.T(x+34, p.y + i*40, l, fb, INK)
        p.y += len(lines)*40 + 18
    if calendar:
        p.y += 10
        p.T(x, p.y, calendar_title, F("b", 30), INK)
        p.y += 46
        fd = F("b", 28); ft = F("r", 28)
        for date, txt in calendar:
            lines = p.wrap(txt, ft, w-170)
            p.T(x, p.y, date, fd, RED)
            for i, l in enumerate(lines): p.T(x+150, p.y + i*38, l, ft, INK)
            p.y += len(lines)*38 + 14
            xx = x
            while xx < x+w:
                p.line(xx, p.y-6, min(xx+4, x+w), p.y-6, FAINT, 0.8); xx += 10
            p.y += 4
    p.y += 26

def rates(p, items):
    x, w = M, W-2*M; gap = 26; cw = (w-gap)/2; h = 190
    for k, r in enumerate(items):
        cx = x + k*(cw+gap)
        p.rect(cx, p.y, cw, h, outline=INK, width=1.5)
        p.T(cx+cw/2, p.y+18, r["ad"], F("b", 28), INK, "ma")
        p.line(cx+30, p.y+60, cx+cw-30, p.y+60, FAINT, 1)
        p.T(cx+cw/2, p.y+72, r["oran"], F("b", 56), INK, "ma")
        col = {"sabit": SOFT, "artis": RED, "indirim": GREEN}[r["yon"]]
        p.T(cx+cw/2, p.y+142, r["etiket"], F("bi", 26), col, "ma")
    p.y += h + 34

def footer(p, text):
    p.line(M, p.y, W-M, p.y, INK, 1)
    p.y += 12
    for l in p.wrap(text, F("i", 21), W-2*M):
        p.T(M, p.y, l, F("i", 21), SOFT); p.y += 28
    p.y += 30

def finish(p, path, minh):
    h = max(p.y, minh)
    img = p.img.crop((0, 0, W*S, h*S))
    # kâğıt dokusu: hafif gren + kenar kararması
    random.seed(7)
    noise = Image.effect_noise((W*S//2, h*S//2), 18).resize((W*S, h*S)).filter(ImageFilter.GaussianBlur(1))
    tex = Image.merge("RGB", [noise.point(lambda v: v//14 + 120)]*3)
    img = ImageChops.add(img, tex, scale=1.0, offset=-128)
    vig = Image.new("L", (W, h), 0); vd = ImageDraw.Draw(vig)
    for k in range(60):
        vd.rectangle([k, k, W-k, h-k], outline=int(70*(1-k/60)**2))
    vig = vig.resize((W*S, h*S)).filter(ImageFilter.GaussianBlur(10*S))
    img.paste(Image.new("RGB", img.size, (120, 96, 60)), (0, 0), vig)
    img = img.resize((W, h), Image.LANCZOS)
    img.save(path, optimize=True)
    return h

pages = D["sayfalar"]; total = len(pages)
built = []
for i, pg in enumerate(pages, 1):
    p = Page()
    masthead(p, i, total, pg["baslik"])
    for blk in pg["bloklar"]:
        t = blk["tur"]
        if t == "varlik_buyuk":
            p.y = asset_block(p, M, p.y, W-2*M, blk, True) + 30
        elif t == "varlik_cift":
            gap = 40; cw = (W-2*M-gap)/2
            y1 = asset_block(p, M, p.y, cw, blk["sol"], False)
            p.line(M+cw+gap/2, p.y, M+cw+gap/2, y1, FAINT, 1)
            y2 = asset_block(p, M+cw+gap, p.y, cw, blk["sag"], False)
            p.y = max(y1, y2) + 30
        elif t == "not":
            note(p, blk["metin"], blk.get("baslik"))
        elif t == "haber":
            news(p, blk["baslik"], blk["maddeler"], blk.get("takvim_baslik"), blk.get("takvim"))
        elif t == "faiz":
            rates(p, blk["kararlar"])
    footer(p, pg.get("dipnot", D.get("dipnot", "")))
    built.append(p)

minh = max(p.y for p in built)
for i, p in enumerate(built, 1):
    path = os.path.join(OUTDIR, f"sayfa-{i}.png")
    h = finish(p, path, minh)
    print(path, W, h)
