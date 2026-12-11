// Sabah Piyasa Gazetesi — iPhone widget (Scriptable uygulaması için)
// 1) App Store'dan ücretsiz "Scriptable" uygulamasını kur.
// 2) Scriptable'da + ile yeni script aç, bu dosyanın tamamını yapıştır.
// 3) SITE satırı hazır, değiştirme.
// 4) Ana ekrana Scriptable widget'ı ekle (orta ya da büyük boy), widget'a basılı tut > Düzenle > Script: bu script.
const SITE = "https://sezerinci59-sys.github.io/PiyasaG-nl-k/";

const buyuk = config.widgetFamily === "large";
const resimAdresi = SITE + (buyuk ? "ozet-buyuk.png" : "ozet-orta.png") + "?v=" + Date.now();

const w = new ListWidget();
w.backgroundColor = new Color("#f2e9d4");
w.setPadding(0, 0, 0, 0);
w.url = SITE; // dokununca siteyi açar
try {
  const img = await new Request(resimAdresi).loadImage();
  w.backgroundImage = img;
} catch (e) {
  const t = w.addText("Gazete yüklenemedi");
  t.textColor = new Color("#261e18");
}
w.refreshAfterDate = new Date(Date.now() + 60 * 60 * 1000); // saatte bir yenile
if (config.runsInWidget) Script.setWidget(w); else await (buyuk ? w.presentLarge() : w.presentMedium());
Script.complete();
