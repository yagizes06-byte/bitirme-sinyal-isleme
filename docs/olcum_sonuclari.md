# Ölçüm sonuçları (Adım 6)

## 1. Kart ↔ bağımsız hesap uyumu (41 gerçek olay, kalem tıklaması)

| Büyüklük | Mutlak fark: ortalama ± std | En büyük | Hedef (paket çözünürlüğünün yarısı) |
|---|---|---|---|
| Tepe ivme (g) | 0,0025 ± 0,0016 | 0,0049 | ≤ 0,005: sağlandı |
| HIC15 | 0,024 ± 0,015 | 0,049 | ≤ 0,05: sağlandı |
| Δv (m/s) | 0,0002 ± 0,0002 | 0,0005 | ≤ 0,0005: sağlandı |
| Darbe süresi (µs) | 0,26 ± 0,25 | 0,50 | ≤ 0,5: sağlandı |
Not: arayüzün kaydı (Blok 7) değerleri 3 ondalıkla yazar; o olaylarda farklar bu yuvarlamayı da içerir.

## 2. Yanlış alarm / özgüllük (41 kalem tıklaması, hepsi "darbe değil")

| Karar | Yanlış alarm | Oran (%95 GA) | Özgüllük |
|---|---|---|---|
| Yazılımın ayrımı | 0/41 | %0,0 (%0,0–%8,6) | %100,0 |
| Yalnız kartın seviyesi (Sarı/Kırmızı = alarm) | 4/41 | %9,8 (%2,7–%23,1) | %90,2 |
Hedef: % ___ (kaynak yok)
Ayrım kuralları: cok_kisa: 31, salinim: 10

## 3. Darbe tespit duyarlılığı

Gerçek "darbe" sınıfından olay yok (kask/manken düzeneği hazır değil): ___
Sentetik etiketli küme (10 darbe + 10 darbe değil): DP 10, YN 0, YP 0, DN 10
duyarlılık %100,0 (%95 GA %69,2–%100,0), özgüllük %100,0, doğruluk %100,0, F1 1,00
Hedef: duyarlılık ≥ %69 ve 30 darbede alt sınır > %69

## 4. İletişim güvenilirliği

| Kayıt | Çerçeve | CRC hatası | Kayıp sira_no | Olay tamam / eksik |
|---|---|---|---|---|
| Canlı test | 294 | 0 | 0 | 10 / 0 |
| Blok 4 | 574 | 0 | 0 | 20 / 0 |
| İletişim 1 m | 300 | 0 | 0 | 0 / 0 |
| İletişim 5 m | 300 | 0 | 0 | 0 / 0 |
| **Toplam** | 1468 | 0 | 0 | 30 / 0 |
Paket kaybı 0/1468; %95 GA üst sınırı %0,3. Hedef: % ___

## 5. Uyarı gecikmesi

Uçtan uca (kart ve bilgisayar saatleri, 11 vuruş): ortalama 372 ± 32 ms (std), ortanca 361, en az 336, en çok 445 ms
Uçtan uca (doğrudan video, 4 vuruş): ortanca 358 ms, en az 332, en çok 412 ms
Hedef (ekip): uçtan uca ≤ 200 ms → sağlanmadı
Yazılımın payı (son paketin okunmasından sonucun yazılmasına, 30 olay): ortalama 7.7 ± 0.8 ms, en çok 10.4 ms. Hedef: ___

## 6. Durağan gürültü

std X/Y/Z = 0.2353 / 0.2554 / 0.3404 g; bileşke en büyük 3.623 g (tetik eşiği 10 g)
