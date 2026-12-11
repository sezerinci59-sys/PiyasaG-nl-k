// Sabah Piyasa Gazetesi — iPhone widget (Scriptable)
// Koyu lacivert tema, her boyda kendini ayarlar. Dokununca siteyi açar.
const SITE = "https://sezerinci59-sys.github.io/PiyasaG-nl-k/";

const RENK = {
  ust: new Color("#0b0f1a"), alt: new Color("#16234a"),
  yazi: Color.white(), soluk: new Color("#9aa6c4"),
  yesil: new Color("#4cd471"), kirmizi: new Color("#ff6b6b"),
  cizgi: new Color("#ffffff", 0.08)
};

async function veriAl() {
  const fm = FileManager.local();
  const yol = fm.joinPath(fm.documentsDirectory(), "piyasa-widget.json");
  try {
    const r = new Request(SITE + "widget.json?v=" + Date.now());
    r.timeoutInterval = 15;
    const d = await r.loadJSON();
    fm.writeString(yol, JSON.stringify(d));
    return d;
  } catch (e) {
    if (fm.fileExists(yol)) return JSON.parse(fm.readString(yol));
    return null;
  }
}

function grafik(seri, renk, w, h) {
  const dc = new DrawContext();
  dc.size = new Size(w, h); dc.opaque = false; dc.respectScreenScale = true;
  const lo = Math.min(...seri), hi = Math.max(...seri), rng = (hi - lo) || 1;
  const p = new Path();
  seri.forEach((v, i) => {
    const pt = new Point(2 + i * (w - 6) / (seri.length - 1), h - 3 - (v - lo) / rng * (h - 6));
    i === 0 ? p.move(pt) : p.addLine(pt);
  });
  dc.addPath(p); dc.setStrokeColor(renk); dc.setLineWidth(2); dc.strokePath();
  const son = seri[seri.length - 1];
  const sx = w - 4, sy = h - 3 - (son - lo) / rng * (h - 6);
  dc.setFillColor(renk); dc.fillEllipse(new Rect(sx - 2.5, sy - 2.5, 5, 5));
  return dc.getImage();
}

function degisimYazi(v) {
  const ok = v >= 0 ? "▲" : "▼";
  return ok + " %" + Math.abs(v).toFixed(2).replace(".", ",");
}

// Liste satırı: ad + değer solda, grafik ortada, değişim sağda
function satir(ana, k, buyukYazi) {
  const renk = k.degisim >= 0 ? RENK.yesil : RENK.kirmizi;
  const s = ana.addStack(); s.layoutHorizontally(); s.centerAlignContent();
  const sol = s.addStack(); sol.layoutVertically(); sol.size = new Size(buyukYazi ? 120 : 105, 0);
  const ad = sol.addText(k.ad); ad.font = Font.mediumSystemFont(11); ad.textColor = RENK.soluk; ad.lineLimit = 1;
  const dg = sol.addText(k.deger); dg.font = Font.boldSystemFont(buyukYazi ? 17 : 15); dg.textColor = RENK.yazi;
  dg.lineLimit = 1; dg.minimumScaleFactor = 0.6;
  s.addSpacer();
  const im = s.addImage(grafik(k.seri, renk, 90, 26)); im.imageSize = new Size(90, 26);
  s.addSpacer(8);
  const dt = s.addText(degisimYazi(k.degisim)); dt.font = Font.semiboldSystemFont(12); dt.textColor = renk;
  dt.lineLimit = 1; dt.minimumScaleFactor = 0.7;
}

// Kutu: küçük ve orta widget için
function kutu(ana, k, genislik) {
  const renk = k.degisim >= 0 ? RENK.yesil : RENK.kirmizi;
  const s = ana.addStack(); s.layoutVertically(); s.size = new Size(genislik, 0);
  const ad = s.addText(k.ad); ad.font = Font.mediumSystemFont(11); ad.textColor = RENK.soluk; ad.lineLimit = 1;
  const dg = s.addText(k.deger); dg.font = Font.boldSystemFont(17); dg.textColor = RENK.yazi;
  dg.lineLimit = 1; dg.minimumScaleFactor = 0.6;
  const alt = s.addStack(); alt.layoutHorizontally(); alt.centerAlignContent();
  const dt = alt.addText(degisimYazi(k.degisim)); dt.font = Font.semiboldSystemFont(11); dt.textColor = renk;
  alt.addSpacer(6);
  const gw = Math.max(30, genislik - 72);
  const im = alt.addImage(grafik(k.seri, renk, gw, 18)); im.imageSize = new Size(gw, 18);
}

function baslik(w, tarih, kisa) {
  const h = w.addStack(); h.layoutHorizontally(); h.centerAlignContent();
  const t = h.addText(kisa ? "Piyasa" : "Sabah Piyasa Gazetesi");
  t.font = new Font("Georgia-Bold", kisa ? 14 : 15); t.textColor = RENK.yazi;
  h.addSpacer();
  if (!kisa) {
    const d = h.addText(tarih.split(",")[0]); d.font = Font.mediumSystemFont(11); d.textColor = RENK.soluk;
  }
}

const w = new ListWidget();
const g = new LinearGradient(); g.colors = [RENK.ust, RENK.alt]; g.locations = [0, 1];
w.backgroundGradient = g;
w.url = SITE;
w.refreshAfterDate = new Date(Date.now() + 60 * 60 * 1000);

const veri = await veriAl();
const boy = config.widgetFamily || "large";

if (!veri) {
  const t = w.addText("Veri yüklenemedi"); t.textColor = RENK.yazi;
} else {
  const V = veri.varliklar;
  if (boy === "small") {
    w.setPadding(12, 12, 12, 12);
    baslik(w, veri.tarih, true); w.addSpacer(6);
    kutu(w, V[0], 130); w.addSpacer(8); kutu(w, V[1], 130);
  } else if (boy === "medium") {
    w.setPadding(12, 14, 12, 14);
    baslik(w, veri.tarih, false); w.addSpacer(8);
    for (let r = 0; r < 2; r++) {
      const sat = w.addStack(); sat.layoutHorizontally();
      kutu(sat, V[r * 2], 145); sat.addSpacer(); kutu(sat, V[r * 2 + 1], 145);
      if (r === 0) w.addSpacer(8);
    }
  } else {
    w.setPadding(14, 16, 14, 16);
    baslik(w, veri.tarih, false); w.addSpacer(8);
    const adet = Math.min(V.length, 8);
    for (let i = 0; i < adet; i++) {
      satir(w, V[i], true);
      if (i < adet - 1) w.addSpacer();
    }
  }
}

if (config.runsInWidget) Script.setWidget(w);
else await w.presentLarge();
Script.complete();
