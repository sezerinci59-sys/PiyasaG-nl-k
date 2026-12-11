"""Tek komutla siteyi günceller: veri JSON -> sayfa-1..3.jpg, ozet-*.png, widget.json, index.html
Kullanım (depo kökünden): python3 -I arac/derle.py veri/veri-YYYY-AA-GG.json
"""
import os, sys, subprocess, tempfile, shutil
from PIL import Image
kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
veri = os.path.abspath(sys.argv[1]); arac = os.path.join(kok, "arac")
tmp = tempfile.mkdtemp()
def run(*a): subprocess.run([sys.executable, "-I", *a], check=True)
run(os.path.join(arac, "gazete.py"), veri, tmp)
for i in (1, 2, 3):
    Image.open(os.path.join(tmp, f"sayfa-{i}.png")).convert("RGB").save(
        os.path.join(kok, f"sayfa-{i}.jpg"), quality=86, optimize=True, progressive=True)
run(os.path.join(arac, "widget.py"), veri, tmp)
for f in ("ozet-orta.png", "ozet-buyuk.png", "widget.json"):
    shutil.copy(os.path.join(tmp, f), os.path.join(kok, f))
run(os.path.join(arac, "site_yap.py"), veri, os.path.join(kok, "index.html"))
shutil.rmtree(tmp)
print("Site dosyaları güncellendi.")
