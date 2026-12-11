"""Widget görselleri: veri.json -> ozet-buyuk.png (büyük widget) ve ozet-orta.png (orta widget).
Kullanım: python3 -I widget.py veri.json cikti_klasoru
"""
import json, sys, os, random
from PIL import Image, ImageDraw, ImageFont

D = json.load(open(sys.argv[1], encoding="utf-8")); OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
LIB = "/usr/share/fonts/truetype/liberation/LiberationSerif-"
def F(k, s): return ImageFont.truetype(LIB + {"r":"Regular","b":"Bold","i":"Italic"}[k] + ".ttf", s)
PAPER=(242,233,212); INK=(38,30,24); SOFT=(92,78,64); RED=(158,44,38); GREEN=(46,98,52); BOX=(234,223,198)
def fmt(v, dec):
    return f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")

# varlıkları sırayla topla
V = {}
for p in D["sayfalar"]:
    for b in p["bloklar"]:
        if b["tur"] == "varlik_buyuk": V[b["ad"]] = b
        elif b["tur"] == "varlik_cift": V[b["sol"]["ad"]] = b["sol"]; V[b["sag"]["ad"]] = b["sag"]

def kutu(d, x, y, w, h, ad, k):
    s = k["seri"]; son, onc = s[-1], s[-2]; deg = (son/onc - 1)*100
    renk = GREEN if deg >= 0 else RED
    d.rectangle([x, y, x+w, y+h], fill=BOX, outline=INK, width=3)
    d.text((x+24, y+20), ad, font=F("b", 38), fill=SOFT)
    deger = k.get("on_ek", "") + fmt(son, k.get("ondalik", 2))
    d.text((x+24, y+70), deger, font=F("b", 66), fill=INK)
    ok = "▲" if deg >= 0 else "▼"
    d.text((x+24, y+150), f"{ok} %{fmt(abs(deg),2)} günlük", font=F("b", 34), fill=renk)
    # mini grafik
    gx0, gx1, gy0, gy1 = x+24, x+w-24, y+200, y+h-22
    lo, hi = min(s), max(s); rng = (hi-lo) or 1
    pts = [(gx0 + i*(gx1-gx0)/(len(s)-1), gy1 - (v-lo)/rng*(gy1-gy0)) for i, v in enumerate(s)]
    d.polygon(pts + [(gx1, gy1), (gx0, gy1)], fill=(222,208,180))
    d.line(pts, fill=INK, width=4, joint="curve")
    ex, ey = pts[-1]; d.ellipse([ex-8, ey-8, ex+8, ey+8], fill=renk, outline=INK, width=2)

def kagit(img):
    px = img.load(); random.seed(7)
    for _ in range(img.size[0]*img.size[1]//18):
        x = random.randrange(img.size[0]); y = random.randrange(img.size[1]); r, g, b = px[x, y]
        n = random.randint(-10, 6); px[x, y] = (max(0,r+n), max(0,g+n), max(0,b+n))
    return img

def baslik(d, W, tarih):
    d.text((W//2, 22), D["gazete_adi"], font=F("b", 60), fill=INK, anchor="ma")
    d.line([30, 98, W-30, 98], fill=INK, width=4); d.line([30, 106, W-30, 106], fill=INK, width=2)
    d.text((W//2, 116), tarih, font=F("i", 32), fill=SOFT, anchor="ma")

def yap(isim, adlar, sutun, H):
    W = 1200; img = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(img)
    baslik(d, W, D["tarih"])
    top = 168; gap = 24; satir = (len(adlar) + sutun - 1)//sutun
    bw = (W - 60 - gap*(sutun-1))//sutun; bh = (H - top - 30 - gap*(satir-1))//satir
    for i, a in enumerate(adlar):
        r, c = divmod(i, sutun)
        kutu(d, 30 + c*(bw+gap), top + r*(bh+gap), bw, bh, a, V[a])
    kagit(img).save(os.path.join(OUT, isim), optimize=True)

yap("ozet-orta.png", ["GRAM ALTIN", "BITCOIN", "S&P 500", "BIST 100"], 2, 760)
yap("ozet-buyuk.png", ["GRAM ALTIN", "BITCOIN", "S&P 500", "NASDAQ", "BIST 100", "DOLAR / TL"], 2, 1300)
print("ok")

# --- widget.json: Scriptable widget'ı bu veriyle kendi çizer ---
GUZEL = {"GRAM ALTIN": "Gram Altın", "BITCOIN": "Bitcoin", "ETHEREUM": "Ethereum", "S&P 500": "S&P 500",
         "NASDAQ": "Nasdaq", "DOW JONES": "Dow Jones", "BIST 100": "BIST 100", "DOLAR / TL": "Dolar", "EURO / TL": "Euro"}
SIRA = ["GRAM ALTIN", "BITCOIN", "ETHEREUM", "BIST 100", "DOLAR / TL", "S&P 500", "NASDAQ", "EURO / TL"]
AYLAR = {"Oca": 1, "Şub": 2, "Mar": 3, "Nis": 4, "May": 5, "Haz": 6, "Tem": 7, "Ağu": 8, "Eyl": 9, "Eki": 10, "Kas": 11, "Ara": 12}
import datetime as _dt, re as _re
_yil = int(_re.search(r"(20\d\d)", D["tarih"]).group(1))

def tarihler(etiketler):
    """'11 Kas' gibi etiketleri tarihe çevirir; yıl dönümünü geriye doğru hesaplar."""
    out, yil, onceki_ay = [], _yil, None
    for e in reversed(etiketler):
        g, a = e.split()[:2]; ay = AYLAR.get(a[:3])
        if ay is None: return None
        if onceki_ay is not None and ay > onceki_ay: yil -= 1
        onceki_ay = ay; out.append(_dt.date(yil, ay, int(g)))
    return list(reversed(out))

def degisim(s, t, gun):
    """Son değerin 'gun' gün önceki (ya da ondan hemen önceki) değere göre % değişimi."""
    if t is None or len(t) != len(s):
        i = max(0, len(s) - 1 - {1: 1, 7: 5, 30: 21}[gun])
    else:
        hedef = t[-1] - _dt.timedelta(days=gun); i = 0
        for j, d in enumerate(t):
            if d <= hedef: i = j
    return round((s[-1]/s[i] - 1)*100, 2)

# Değerin yanına yazılan birim ($ olanlarda işaret zaten değerin başında)
BIRIM = {"GRAM ALTIN": "TL", "BIST 100": "puan", "DOLAR / TL": "TL", "EURO / TL": "TL",
         "S&P 500": "puan", "NASDAQ": "puan", "DOW JONES": "puan"}
liste = []
for a in SIRA:
    if a not in V: continue
    k = V[a]; s = k["seri"]; t = tarihler(k.get("etiketler", []))
    liste.append({"ad": GUZEL.get(a, a), "deger": k.get("on_ek", "") + fmt(s[-1], k.get("ondalik", 2)),
                  "degisim": round((s[-1]/s[-2] - 1)*100, 2), "gunluk": round((s[-1]/s[-2] - 1)*100, 2),
                  "haftalik": degisim(s, t, 7), "aylik": degisim(s, t, 30), "seri": s[-31:],
                  "birim": BIRIM.get(a, "")})
json.dump({"tarih": D["tarih"], "varliklar": liste}, open(os.path.join(OUT, "widget.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("widget.json ok")

# --- manşetler: haber bloklarındaki "kisa" listesi (yoksa maddelerin ilk 60 harfi) ---
tr_m, dn_m = [], []
for p in D["sayfalar"]:
    for b in p["bloklar"]:
        if b["tur"] != "haber": continue
        kisa = b.get("kisa") or [m if len(m) <= 60 else m[:57].rsplit(" ", 1)[0] + "…" for m in b["maddeler"]]
        (dn_m if "Dünya" in b["baslik"] else tr_m).extend(kisa)
mansetler = []
for i in range(max(len(tr_m), len(dn_m))):
    if i < len(tr_m): mansetler.append({"etiket": "TR", "metin": tr_m[i]})
    if i < len(dn_m): mansetler.append({"etiket": "DÜNYA", "metin": dn_m[i]})
wj = os.path.join(OUT, "widget.json"); j = json.load(open(wj, encoding="utf-8")); j["mansetler"] = mansetler
json.dump(j, open(wj, "w", encoding="utf-8"), ensure_ascii=False)
print("manşetler ok", len(mansetler))
