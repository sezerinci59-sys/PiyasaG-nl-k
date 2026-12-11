"""index.html üretir: 3 sayfa resmi + her sayfanın altında okunur yazı (notlar, haberler, takvim).
Kullanım: python3 -I arac/site_yap.py veri/veri-GG.json index.html
"""
import json, sys, html
D = json.load(open(sys.argv[1], encoding="utf-8")); OUT = sys.argv[2]
e = html.escape

def yazi_blok(p):
    notlar, parca = [], []
    for b in p["bloklar"]:
        if b["tur"] == "not":
            notlar.append(f"<p class='not'>{e(b['metin'])}</p>")
        elif b["tur"] == "haber":
            li = "".join(f"<li>{e(m)}</li>" for m in b["maddeler"])
            tk = "".join(f"<tr><th>{e(t)}</th><td>{e(x)}</td></tr>" for t, x in b.get("takvim", []))
            parca.append(f"<h3>{e(b['baslik'])}</h3><ul>{li}</ul>")
            if tk: parca.append(f"<h3>{e(b.get('takvim_baslik','Takvim'))}</h3><table>{tk}</table>")
        elif b["tur"] == "faiz":
            rows = "".join(f"<tr><th>{e(k['ad'])}</th><td><b>{e(k['oran'])}</b> · {e(k['etiket'])}</td></tr>" for k in b["kararlar"])
            parca.append(f"<h3>Faiz Kararları</h3><table>{rows}</table>")
    return "".join(notlar) + "".join(parca)

ADLAR = ["Altın & Kripto", "ABD & Dünya", "Türkiye & Faiz"]
bolumler = []
for i, p in enumerate(D["sayfalar"], 1):
    lazy = "" if i == 1 else ' loading="lazy"'
    bolumler.append(f"""  <section id="s{i}">
    <img src="sayfa-{i}.jpg" alt="Sayfa {i}: {e(p.get('baslik',''))}"{lazy}>
    <div class="yazi"><h2>{e(p.get('baslik',''))}</h2>{yazi_blok(p)}</div>
  </section>""")
nav = "\n".join(f'  <a href="#s{i}"{" class=\"on\"" if i == 1 else ""}>{a}</a>' for i, a in enumerate(ADLAR, 1))

open(OUT, "w", encoding="utf-8").write(f"""<!DOCTYPE html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Sabah Piyasa Gazetesi</title>
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Piyasa Özeti">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="theme-color" content="#f2e9d4">
<link rel="apple-touch-icon" sizes="180x180" href="logo-180.png">
<link rel="icon" type="image/png" sizes="192x192" href="logo-192.png">
<link rel="manifest" href="manifest.webmanifest">
<style>
  html,body{{margin:0;background:#e6dcc3;color:#261e18;font-family:Georgia,"Times New Roman",serif;-webkit-text-size-adjust:100%}}
  .bar{{position:sticky;top:0;z-index:5;display:flex;gap:6px;justify-content:center;padding:calc(env(safe-area-inset-top) + 8px) 8px 8px;background:#f2e9d4;border-bottom:2px solid #261e18}}
  .bar a{{flex:1;max-width:160px;text-align:center;padding:9px 4px;border:1.5px solid #261e18;color:#261e18;text-decoration:none;font-weight:bold;font-size:15px;background:#eadfc6}}
  .bar a.on{{background:#261e18;color:#f2e9d4}}
  main{{max-width:820px;margin:0 auto;padding:10px 8px 40px}}
  section{{scroll-margin-top:70px;margin-bottom:22px}}
  section img{{display:block;width:100%;height:auto;box-shadow:0 2px 10px rgba(0,0,0,.25)}}
  .ipucu{{text-align:center;font-style:italic;font-size:14px;color:#5c4e40;margin:4px 0 10px}}
  .tarih{{text-align:center;font-size:15px;color:#5c4e40;margin:2px 0 0}}
  .yazi{{background:#f2e9d4;border:1.5px solid #261e18;border-top:0;padding:14px 16px 16px;font-size:18px;line-height:1.5}}
  .yazi h2{{margin:0 0 8px;font-size:22px;border-bottom:3px double #261e18;padding-bottom:4px}}
  .yazi h3{{margin:16px 0 6px;font-size:19px;font-variant:small-caps;letter-spacing:.5px}}
  .yazi ul{{margin:0;padding-left:20px}} .yazi li{{margin:6px 0}}
  .yazi .not{{margin:8px 0;padding:8px 12px;background:#eadfc6;border-left:4px solid #9e2c26;font-style:italic}}
  .yazi table{{width:100%;border-collapse:collapse}}
  .yazi th{{text-align:left;white-space:nowrap;vertical-align:top;padding:6px 12px 6px 0;color:#9e2c26}}
  .yazi td{{padding:6px 0;border-bottom:1px dotted #96866f}}
  #tam{{display:none;position:fixed;inset:0;z-index:20;background:#1b1612;overflow:auto;-webkit-overflow-scrolling:touch}}
  #tam img{{display:block;width:100%;height:auto}}
  #kapat{{position:fixed;top:calc(env(safe-area-inset-top) + 10px);right:12px;z-index:21;display:none;padding:8px 14px;border:0;border-radius:20px;background:#f2e9d4;color:#261e18;font:bold 16px Georgia,serif}}
</style>
</head>
<body>
<nav class="bar">
{nav}
</nav>
<main>
  <p class="tarih">{e(D['tarih'])}</p>
  <p class="ipucu">Sayfaya dokun, tam ekran aç. Haberlerin yazısı her sayfanın altında.</p>
{chr(10).join(bolumler)}
  <p class="ipucu">{e(D.get('dipnot',''))}</p>
</main>
<div id="tam"><img alt=""></div>
<button id="kapat">Kapat ✕</button>
<script>
  const v = Date.now().toString().slice(0, -5);
  document.querySelectorAll('section img').forEach(i => i.src = i.getAttribute('src') + '?v=' + v);
  const tam = document.getElementById('tam'), kapat = document.getElementById('kapat');
  document.querySelectorAll('section img').forEach(i => i.addEventListener('click', () => {{
    tam.querySelector('img').src = i.src; tam.style.display = 'block'; kapat.style.display = 'block'; tam.scrollTop = 0;
  }}));
  kapat.addEventListener('click', () => {{ tam.style.display = 'none'; kapat.style.display = 'none'; }});
  const links = [...document.querySelectorAll('.bar a')];
  const io = new IntersectionObserver(es => es.forEach(e => {{
    if (e.isIntersecting) links.forEach(a => a.classList.toggle('on', a.getAttribute('href') === '#' + e.target.id));
  }}), {{rootMargin: '-40% 0px -55% 0px'}});
  document.querySelectorAll('section').forEach(s => io.observe(s));
</script>
</body>
</html>
""")
print("index.html ok")
