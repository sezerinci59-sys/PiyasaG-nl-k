# Günlük veri dosyası (veri/veri-YYYY-AA-GG.json)

Her gün bir önceki günün dosyasını kopyalayıp yalnızca şunları değiştir:

- `tarih`: "12 Aralık 2026, Cumartesi" biçiminde (Türkçe ay ve gün adı).
- `alt_baslik`: "Borsalar: 11 Aralık kapanışı" (kullanılan son kapanış günü).
- Her varlık bloğunda (`varlik_buyuk`, ve `varlik_cift` içindeki `sol`/`sag`):
  - `seri`: sona yeni kapanış değerini EKLE, baştan en eski değeri SİL (uzunluk aynı kalsın, ~22).
  - `etiketler`: aynı şekilde sona "11 Ara" gibi yeni etiketi ekle, baştakini sil.
  - Değerler sayı olarak yazılır, nokta ondalıkla: 6067.04 (6.067,04 değil).
  - O varlık için yeni kapanış yoksa (ör. hafta sonu borsa) seriyi DEĞİŞTİRME.
  - Eklemeden önce `etiketler`in son elemanına bak: o gün zaten varsa tekrar ekleme (ör. pazartesi, cumanın kapanışı cumartesi eklenmiştir).
  - Kripto (BITCOIN, ETHEREUM) her gün güncellenir, hafta sonu dahil.
- `not` blokları: her biri o varlıkla ilgili tek-iki cümlelik güncel gelişme.
- `haber` blokları: `maddeler` 3 güncel haber cümlesi; `takvim` bu haftanın [["15 Ara","..."], ...] olayları (geçmiş günleri çıkar); `kisa` aynı 3 haberin widget için en fazla 55 harflik kısa manşet hâli.
- `faiz` bloğu: TCMB ve Fed son karar; yeni karar yoksa aynen bırak.
- Sayfa sırası ve blok yapısı aynı kalır: 1) Altın ve Kripto 2) ABD Borsası ve Dünya 3) Türkiye ve Faizler.

Sonra depo kökünden: `python3 -I arac/derle.py veri/veri-YYYY-AA-GG.json`
