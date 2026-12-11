// Sabah Piyasa Gazetesi — iPhone widget (Scriptable), terminal teması
// 6 ya da 8 varlık: değer, son bir ayın küçük grafiği, günlük / haftalık / aylık değişim. Altta manşetler.
// Dokununca siteyi açar.
const SITE = "https://sezerinci59-sys.github.io/PiyasaG-nl-k/";
const VARLIKLAR = ["Gram Altın", "Bitcoin", "Ethereum", "BIST 100", "Dolar", "S&P 500", "Euro", "Nasdaq"];

const R = {
  zemin: new Color("#070a07"), yesil: new Color("#33ff88"), soluk: new Color("#6f8f74"),
  kirmizi: new Color("#ff5f56"), beyaz: new Color("#e8f0e8"), mavi: new Color("#7fb0ff"),
  cizgi: new Color("#1f3a24")
};
const mono = (s) => Font.regularMonospacedSystemFont(s);
const monoB = (s) => Font.boldMonospacedSystemFont(s);

async function veriAl() {
  const fm = FileManager.local();
  const yol = fm.joinPath(fm.documentsDirectory(), "piyasa-widget.json");
  try {
    const r = new Request(SITE + "widget.json?v=" + Date.now()); r.timeoutInterval = 15;
    const d = await r.loadJSON(); fm.writeString(yol, JSON.stringify(d)); return d;
  } catch (e) {
    return fm.fileExists(yol) ? JSON.parse(fm.readString(yol)) : null;
  }
}

function yazi(st, metin, font, renk, satir) {
  const t = st.addText(metin); t.font = font; t.textColor = renk;
  t.lineLimit = satir || 1; t.minimumScaleFactor = 0.5; return t;
}

function cizgi(w) {
  const s = w.addStack(); s.backgroundColor = R.cizgi; s.size = new Size(0, 1); s.addSpacer();
}

function yuzde(v, ondalik) {
  if (typeof v !== "number") return "–";
  return (v >= 0 ? "+" : "-") + Math.abs(v).toFixed(ondalik).replace(".", ",") + "%";
}

// Son bir ayın küçük çizgi grafiği
function grafik(seri, renk, en, boy) {
  const dc = new DrawContext();
  dc.size = new Size(en * 3, boy * 3); dc.opaque = false; dc.respectScreenScale = false;
  const min = Math.min(...seri), max = Math.max(...seri), aralik = (max - min) || 1;
  const X = (i) => 6 + i * (en * 3 - 12) / (seri.length - 1);
  const Y = (v) => 6 + (1 - (v - min) / aralik) * (boy * 3 - 12);
  const yol = new Path();
  seri.forEach((v, i) => i === 0 ? yol.move(new Point(X(i), Y(v))) : yol.addLine(new Point(X(i), Y(v))));
  dc.addPath(yol); dc.setStrokeColor(renk); dc.setLineWidth(4); dc.strokePath();
  const sx = X(seri.length - 1), sy = Y(seri[seri.length - 1]);
  dc.setFillColor(renk); dc.fillEllipse(new Rect(sx - 6, sy - 6, 12, 12));
  return dc.getImage();
}

function gunluk(k) { return typeof k.gunluk === "number" ? k.gunluk : k.degisim; }

function degisimSatiri(st, k, punto) {
  const s = st.addStack(); s.layoutHorizontally(); s.centerAlignContent();
  [["G", gunluk(k)], ["H", k.haftalik], ["A", k.aylik]].forEach(([etiket, v], i) => {
    if (i > 0) s.addSpacer(5);
    yazi(s, etiket, mono(punto), R.soluk);
    s.addSpacer(2);
    yazi(s, yuzde(v, 1), mono(punto), typeof v === "number" && v < 0 ? R.kirmizi : R.yesil);
  });
}

// Tek varlık kutusu: ad, değer, grafik, değişimler
function kutu(st, k, en, grafikBoy, tamDegisim, degerPunto) {
  const c = st.addStack(); c.layoutVertically(); c.size = new Size(en, 0);
  yazi(c, k.ad.toLocaleUpperCase("tr-TR"), mono(9), R.soluk);
  c.addSpacer(1);
  const dg = c.addStack(); dg.layoutHorizontally(); dg.bottomAlignContent();
  yazi(dg, k.deger, monoB(degerPunto), R.beyaz);
  if (k.birim) { dg.addSpacer(3); yazi(dg, k.birim, mono(Math.round(degerPunto * 0.62)), R.soluk); }
  c.addSpacer(3);
  const ay = typeof k.aylik === "number" ? k.aylik : gunluk(k);
  if (k.seri && k.seri.length > 1) {
    const g = c.addImage(grafik(k.seri, ay >= 0 ? R.yesil : R.kirmizi, en, grafikBoy));
    g.imageSize = new Size(en, grafikBoy);
  }
  c.addSpacer(3);
  if (tamDegisim) degisimSatiri(c, k, 9);
  else yazi(c, yuzde(gunluk(k), 2), mono(10), gunluk(k) >= 0 ? R.yesil : R.kirmizi);
}

function manset(w, m, satir) {
  const s = w.addStack(); s.layoutHorizontally(); s.topAlignContent();
  const e = s.addStack(); e.size = new Size(44, 0);
  yazi(e, m.etiket, monoB(9), m.etiket === "TR" ? R.yesil : R.mavi);
  yazi(s, m.metin, mono(11), R.beyaz, satir);
}

const w = new ListWidget();
w.backgroundColor = R.zemin; w.url = SITE;
w.refreshAfterDate = new Date(Date.now() + 60 * 60 * 1000);
const boy = config.widgetFamily || "large";
// Uzun widget: 8 varlık, büyük grafik, 4 manşet. Normal büyük boy: 6 varlık, 3 manşet.
// Widget'ı düzenle > Parameter alanına "uzun" ya da "kisa" yazarak elle seçilebilir.
const param = (args.widgetParameter || "").toLowerCase().trim();
let uzun = !["small", "medium", "large"].includes(boy) || (boy === "large" && Device.screenSize().height >= 870);
if (param === "uzun") uzun = true;
if (param === "kisa" || param === "kısa") uzun = false;
const veri = await veriAl();

if (!veri) {
  yazi(w, "VERİ YÜKLENEMEDİ", monoB(12), R.kirmizi);
} else {
  const V = {}; veri.varliklar.forEach(v => V[v.ad] = v);
  const secili = VARLIKLAR.map(a => V[a]).filter(Boolean);
  w.setPadding(12, 14, 12, 14);
  const ust = w.addStack(); ust.layoutHorizontally(); ust.centerAlignContent();
  yazi(ust, "PİYASA>_", monoB(13), R.yesil); ust.addSpacer();
  if (boy !== "small" && boy !== "medium") { yazi(ust, "G gün · H hafta · A ay", mono(8), R.soluk); ust.addSpacer(); }
  yazi(ust, veri.tarih.split(",")[0], mono(10), R.soluk);
  w.addSpacer(5); cizgi(w); w.addSpacer(6);

  if (boy === "small") {
    secili.slice(0, 2).forEach((k, i) => { kutu(w, k, 130, 18, false, 13); if (i === 0) w.addSpacer(6); });
    w.addSpacer();
  } else if (boy === "medium") {
    const sat = w.addStack(); sat.layoutHorizontally();
    secili.slice(0, 4).forEach((k, i) => { kutu(sat, k, 74, 26, false, 12); if (i < 3) sat.addSpacer(); });
    w.addSpacer();
  } else {
    // Büyük: 2 sütun x 3 satır, sonra manşetler. Esnek boşluklar fazla yeri eşit dağıtır.
    const satirSayisi = uzun ? 4 : 3;
    for (let r = 0; r < satirSayisi; r++) {
      const sat = w.addStack(); sat.layoutHorizontally();
      for (let c = 0; c < 2; c++) {
        const k = secili[r * 2 + c]; if (!k) continue;
        kutu(sat, k, 150, uzun ? 40 : 26, true, uzun ? 15 : 14); if (c === 0) sat.addSpacer();
      }
      if (r < satirSayisi - 1) { w.addSpacer(6); w.addSpacer(); }
    }
    const M = veri.mansetler || [];
    const adet = Math.min(M.length, uzun ? 4 : 3);
    if (adet > 0) {
      w.addSpacer(8); w.addSpacer();
      cizgi(w); w.addSpacer(6);
      yazi(w, "MANŞETLER", monoB(10), R.soluk); w.addSpacer(4);
      for (let i = 0; i < adet; i++) { manset(w, M[i], 1); if (i < adet - 1) w.addSpacer(4); }
    }
  }
}

if (config.runsInWidget) Script.setWidget(w);
else if (boy === "medium") await w.presentMedium();
else await w.presentLarge();
Script.complete();
