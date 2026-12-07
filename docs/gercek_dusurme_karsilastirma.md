# Gerçek düşürme denemesi: kart ↔ bağımsız hesap ve darbe ayrımı

`araclar/gercek_dusurme_karsilastir.py` tarafından üretildi; elle düzenlemeyin.

Veri: donanım ekibinin `hafta6_dusurme` kaydı (15 düşürme, breadboard, yumuşak yüzey). Kalibrasyon: kartın 6 yönlü sabitleri (iki tarafta aynı).

## Kart ile bağımsız hesap arasındaki en büyük mutlak fark

| Büyüklük | En büyük fark | Paketteki çözünürlük |
|---|---|---|
| Tepe ivme | 0,0049 g | 0,01 g |
| HIC15 | 0,049 | 0,1 |
| Δv | 0,0003 m/s | 0,001 m/s |
| Darbe süresi | 0,5 µs | 1 µs |

## Olay olay

| h (cm) | Deneme | Kart tepe (g) | Py tepe (g) | Kart HIC15 | Py HIC15 | Kart Δv (m/s) | Py Δv (m/s) | Ayrım kararı (kural) | Tetik öncesi ort. (g) | İlk 30 ms ort. (g) | Tepe genişliği (ms) | Yön tutarlılığı |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 1 | 16,50 | 16,50 | 3,9 | 3,89 | 1,129 | 1,129 | darbe değil (salinim) | 1,42 | 0,30 | 7,50 | 0,41 |
| 10 | 2 | 10,95 | 10,95 | 2,3 | 2,29 | 0,833 | 0,833 | darbe değil (salinim) | 2,01 | 1,74 | 6,56 | 0,22 |
| 10 | 3 | 17,32 | 17,32 | 4,9 | 4,91 | 1,282 | 1,282 | darbe (darbe) | 0,96 | 0,25 | 8,12 | 0,57 |
| 10 | 4 | 15,86 | 15,86 | 4,9 | 4,91 | 1,493 | 1,493 | darbe değil (salinim) | 1,00 | 0,56 | 5,00 | 0,44 |
| 10 | 5 | 17,34 | 17,34 | 5,4 | 5,36 | 1,444 | 1,444 | darbe değil (salinim) | 1,20 | 0,39 | 5,00 | 0,43 |
| 20 | 1 | 21,66 | 21,66 | 9,6 | 9,63 | 1,493 | 1,493 | darbe (darbe) | 1,13 | 0,23 | 9,38 | 0,56 |
| 20 | 2 | 30,66 | 30,66 | 18,7 | 18,68 | 1,735 | 1,735 | darbe (darbe) | 1,18 | 0,37 | 5,62 | 0,84 |
| 20 | 3 | 21,13 | 21,13 | 4,4 | 4,40 | 1,621 | 1,621 | darbe değil (salinim) | 0,83 | 0,27 | 2,19 | 0,48 |
| 20 | 4 | 53,49 | 53,49 | 34,0 | 34,00 | 2,590 | 2,590 | darbe (darbe) | 0,94 | 0,36 | 3,44 | 0,63 |
| 20 | 5 | 35,10 | 35,10 | 26,2 | 26,16 | 2,027 | 2,027 | darbe (darbe) | 1,16 | 0,27 | 8,44 | 0,57 |
| 30 | 1 | 84,74 | 84,74 | 101,7 | 101,71 | 0,757 | 0,757 | darbe (darbe) | 0,87 | 0,16 | 2,81 | 0,74 |
| 30 | 2 | 46,24 | 46,24 | 27,8 | 27,83 | 2,447 | 2,447 | darbe (darbe) | 1,21 | 0,35 | 3,75 | 0,91 |
| 30 | 3 | 43,65 | 43,65 | 56,0 | 55,97 | 2,611 | 2,611 | darbe (darbe) | 1,60 | 0,43 | 7,19 | 0,61 |
| 30 | 4 | 113,09 | 113,09 | 157,9 | 157,90 | 0,869 | 0,869 | darbe (darbe) | 1,14 | 0,16 | 1,88 | 0,76 |
| 30 | 5 | 35,28 | 35,28 | 26,1 | 26,15 | 2,306 | 2,306 | darbe (darbe) | 0,83 | 0,34 | 6,88 | 0,99 |
