import json
us = ["11 Kas","12 Kas","13 Kas","16 Kas","17 Kas","18 Kas","19 Kas","20 Kas","23 Kas","24 Kas","25 Kas","27 Kas","30 Kas","1 Ara","2 Ara","3 Ara","4 Ara","7 Ara","8 Ara","9 Ara","10 Ara"]
tr = ["11 Kas","12 Kas","13 Kas","16 Kas","17 Kas","18 Kas","19 Kas","20 Kas","23 Kas","24 Kas","25 Kas","26 Kas","27 Kas","30 Kas","1 Ara","2 Ara","3 Ara","4 Ara","7 Ara","8 Ara","9 Ara","10 Ara"]
cr = [f"{d} Kas" for d in range(11,31)] + [f"{d} Ara" for d in range(1,11)]
gold = [6436.47,6260.72,6280.54,6239.94,6237.06,6040.19,5938.91,5731.95,5912.37,5782.91,5823.11,5814.56,5964.82,5924.82,5900.30,5986.94,6122.43,6208.45,6200.16,6174.98,6321.69,6067.04]
btc = [74051,71452,68280,64173,65193,64908,64939,63216,62007,58872,60269,61296,61267,59814,60486,60566,59894,59359,60001,59646,59696,58942,53112,45245,43009,46491,47527,47249,50281,46923]
eth = [2059,2020,1929,1771,1832,1821,1824,1780,1758,1621,1687,1724,1710,1680,1695,1689,1662,1647,1656,1665,1664,1646,1619,1417,1328,1435,1447,1428,1510,1448]
spx = [7619.38,7592.40,7561.67,7416.59,7340.53,7323.63,7175.83,6910.39,7237.17,7201.09,7182.78,7297.49,7344.73,7404.20,7401.26,7405.98,7297.07,7222.54,7257.08,7258.07,7046.57]
ndq = [25466.19,25366.09,25136.27,24509.76,24328.38,24429.88,23879.20,22617.73,24089.56,23733.54,23585.80,24129.50,24479.21,24800.05,24689.01,24773.02,24186.78,23826.04,24026.10,24063.38,23334.34]
dow = [52486.49,52297.09,52347.55,51608.17,50759.42,50198.17,49097.06,48147.33,49595.31,50018.70,50182.95,50774.94,50823.73,50935.33,51257.32,51156.87,50760.79,50420.61,50738.80,50735.17,49148.59]
bist = [11666.42,11811.19,11842.82,11841.81,11661.00,11477.41,11400.09,11131.32,11104.38,10965.93,10655.74,10743.11,10977.01,10944.88,11140.63,11107.58,10888.20,10922.46,10692.37,10665.30,10812.17,10839.46]
usd = [50.2302,50.2545,50.3656,50.3851,50.4167,50.4334,50.4601,50.5697,50.5862,50.6230,50.6775,50.6653,50.7674,50.7936,50.8291,50.8465,50.8786,50.9836,51.0046,51.0434,51.0523,51.0972]
eur = [55.7396,55.6943,55.5597,55.4482,55.5299,55.4032,55.5337,55.5123,55.1921,55.6151,55.6225,55.7266,55.5613,55.3385,55.2452,55.1623,55.1638,55.2624,55.4926,55.5136,55.6467,55.0887]
assert len(us)==len(spx)==len(ndq)==len(dow) and len(tr)==len(bist)==len(usd)==len(eur)==len(gold) and len(cr)==len(btc)==len(eth)

D = {
 "gazete_adi": "Sabah Piyasa Gazetesi",
 "tarih": "11 Aralık 2026, Cuma",
 "alt_baslik": "Borsalar: 10 Aralık kapanışı",
 "dipnot": "Grafikler son bir ayı gösterir. Kaynaklar: doviz.com (altın, BIST, kur), FRED (ABD endeksleri), CoinLore (kripto), haber siteleri.",
 "sayfalar": [
  {"baslik": "Altın ve Kripto", "bloklar": [
    {"tur":"varlik_buyuk","ad":"GRAM ALTIN","birim":"TL","ondalik":2,"eksen_ondalik":0,"seri":gold,"etiketler":tr},
    {"tur":"not","metin":"Fed faiz artırınca gram altın 10 Aralık'ta sert geriledi. Bir ay önce 6.436 TL seviyesindeydi."},
    {"tur":"varlik_buyuk","ad":"BITCOIN","on_ek":"$","ondalik":0,"seri":btc,"etiketler":cr},
    {"tur":"not","metin":"Bitcoin bir ayda yaklaşık %37 değer kaybetti; 5 Aralık'ta 43 bin dolara kadar indi."},
    {"tur":"varlik_buyuk","ad":"ETHEREUM","on_ek":"$","ondalik":0,"seri":eth,"etiketler":cr},
    {"tur":"not","metin":"ABD'de yıllık enflasyon %3,7'de kalınca ETH 1.500 doların altında kaldı."}
  ]},
  {"baslik": "ABD Borsası ve Dünya", "bloklar": [
    {"tur":"varlik_buyuk","ad":"S&P 500","birim":"puan","ondalik":2,"eksen_ondalik":0,"seri":spx,"etiketler":us},
    {"tur":"varlik_cift",
     "sol":{"ad":"NASDAQ","ondalik":0,"seri":ndq,"etiketler":us},
     "sag":{"ad":"DOW JONES","ondalik":0,"seri":dow,"etiketler":us}},
    {"tur":"not","metin":"Fed'in faiz artışı, inatçı enflasyon ve yapay zekâ yatırımlarının finansmanına dair endişeyle üç endeks de yaklaşık %3 düştü. Dow 1.587 puan, Nvidia %5,5 kaybetti."},
    {"tur":"haber","baslik":"Dünyadan Haberler","maddeler":[
      "Fed faizi 0,25 puan artırarak %4,00–4,25 aralığına çıkardı ve 2027'de en az iki artış daha sinyali verdi (9 Aralık).",
      "ABD'de Kasım ayı enflasyonu yıllık %3,7, çekirdek enflasyon %2,9 oldu.",
      "Büyük teknoloji hisselerinde satış: 10 Aralık'taki düşüşün çoğu Nvidia, Apple, Microsoft, Alphabet ve Amazon'dan geldi."],
     "takvim_baslik":"Haftanın Takvimi","takvim":[
      ["15 Ara","ABD üretici fiyatları (ÜFE)"],
      ["16 Ara","ABD perakende satışlar, İngiltere enflasyonu"],
      ["17 Ara","Avrupa Merkez Bankası ve İngiltere Merkez Bankası faiz kararları"],
      ["18 Ara","Japonya enflasyonu, Almanya IFO güven endeksi"]]}
  ]},
  {"baslik": "Türkiye ve Faizler", "bloklar": [
    {"tur":"varlik_buyuk","ad":"BIST 100","birim":"puan","ondalik":2,"eksen_ondalik":0,"seri":bist,"etiketler":tr},
    {"tur":"varlik_cift",
     "sol":{"ad":"DOLAR / TL","birim":"TL","ondalik":2,"seri":usd,"etiketler":tr},
     "sag":{"ad":"EURO / TL","birim":"TL","ondalik":2,"seri":eur,"etiketler":tr}},
    {"tur":"not","metin":"BIST 100, TCMB kararı günü %0,25 yükselişle 10.839 puandan kapandı; bir ayda yaklaşık %7 geriledi. Dolar bir ayda 50,23 TL'den 51,10 TL'ye çıktı."},
    {"tur":"haber","baslik":"Türkiye Gündemi","maddeler":[
      "TCMB, yılın son toplantısında politika faizini beklendiği gibi %36'da sabit tuttu (10 Aralık).",
      "Asgari Ücret Tespit Komisyonu 2027 için ilk kez 9 Aralık'ta toplandı; TÜRK-İŞ katılmadı. İkinci toplantı 15 Aralık'ta.",
      "Piyasanın yıl sonu enflasyon beklentisi geriledi ama Orta Vadeli Program'ın öngörüsünün üzerinde kaldı."],
     "takvim_baslik":"Haftanın Takvimi","takvim":[
      ["15 Ara","Asgari ücret 2. toplantı; inşaat üretim endeksi; Kasım bütçesi"],
      ["16 Ara","TCMB Kasım konut fiyat endeksi"],
      ["17 Ara","PPK toplantı özeti; konut satışları"]]},
    {"tur":"faiz","kararlar":[
      {"ad":"TCMB · 10 Aralık","oran":"%36","yon":"sabit","etiket":"Değişmedi"},
      {"ad":"Fed · 9 Aralık","oran":"%4,00–4,25","yon":"artis","etiket":"0,25 puan artış"}]}
  ]}
 ]
}
json.dump(D, open("veri-2026-12-11.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
print("ok")
