// Sabah Piyasa Gazetesi — iPhone widget (Scriptable), terminal teması
// Üstte 4 rakam, altta Türkiye ve dünya manşetleri. Dokununca siteyi açar.
const SITE = "https://sezerinci59-sys.github.io/PiyasaG-nl-k/";
const RAKAMLAR = ["Gram Altın", "Bitcoin", "BIST 100", "Dolar"];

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
  t.lineLimit = satir || 1; t.minimumScaleFactor = 0.6; return t;
}

function cizgi(w) {
  const s = w.addStack(); s.backgroundColor = R.cizgi; s.size = new Size(0, 1); s.addSpacer();
}

function rakam(st, k) {
  const up = k.degisim >= 0;
  const c = st.addStack(); c.layoutVertically();
  yazi(c, k.ad.toLocaleUpperCase("tr-TR"), mono(9), R.soluk);
  yazi(c, k.deger, monoB(14), R.beyaz);
  yazi(c, (up ? "+" : "-") + Math.abs(k.degisim).toFixed(2).replace(".", ",") + "%", mono(11), up ? R.yesil : R.kirmizi);
}

function manset(w, m) {
  const s = w.addStack(); s.layoutHorizontally(); s.topAlignContent();
  const e = s.addStack(); e.size = new Size(44, 0);
  yazi(e, m.etiket, monoB(9), m.etiket === "TR" ? R.yesil : R.mavi);
  yazi(s, m.metin, mono(11), R.beyaz, 2);
}

const w = new ListWidget();
w.backgroundColor = R.zemin; w.url = SITE;
w.refreshAfterDate = new Date(Date.now() + 60 * 60 * 1000);
const boy = config.widgetFamily || "large";
const veri = await veriAl();

if (!veri) {
  yazi(w, "VERİ YÜKLENEMEDİ", monoB(12), R.kirmizi);
} else {
  const V = {}; veri.varliklar.forEach(v => V[v.ad] = v);
  const secili = RAKAMLAR.map(a => V[a]).filter(Boolean);
  w.setPadding(12, 14, 12, 14);
  const ust = w.addStack(); ust.layoutHorizontally();
  yazi(ust, "PİYASA>_", monoB(13), R.yesil); ust.addSpacer();
  yazi(ust, veri.tarih.split(",")[0], mono(10), R.soluk);
  w.addSpacer(6); cizgi(w); w.addSpacer(6);

  if (boy === "small") {
    secili.slice(0, 2).forEach((k, i) => { rakam(w, k); if (i === 0) w.addSpacer(6); });
  } else {
    const sat = w.addStack(); sat.layoutHorizontally();
    secili.forEach((k, i) => { rakam(sat, k); if (i < secili.length - 1) sat.addSpacer(); });
    const M = veri.mansetler || [];
    const adet = boy === "medium" ? 1 : Math.min(M.length, 5);
    if (adet > 0) {
      w.addSpacer(8); cizgi(w); w.addSpacer(6);
      yazi(w, "MANŞETLER", monoB(10), R.soluk); w.addSpacer(4);
      for (let i = 0; i < adet; i++) { manset(w, M[i]); if (i < adet - 1) w.addSpacer(5); }
    }
  }
  w.addSpacer();
}

if (config.runsInWidget) Script.setWidget(w);
else await w.presentLarge();
Script.complete();
