# Donanım ekibiyle kararlar ve açık sorular

Sözleşmenin güncel hali: README.md > "Arayüz sözleşmesi". Bu belge kararların geçmişini ve
henüz açık olan soruları tutar.

## Kesinleşenler (protokol sürümü 1)

| Konu | Karar | Kaynak (donanım ekibinin teyit cevapları, madde no) |
|---|---|---|
| Paket başı | 1. bayt `protokol_surumu`, 2. bayt `paket_tipi` | donanım ekibi |
| ÖZET | 0x01, 29 bayt, donanım README'si 5. bölüm | donanım ekibi |
| DURUM | 0x02, 12 bayt, donanım README'si 5. bölüm | donanım ekibi |
| HAM | 0x03, 13 bayt başlık + n × 12 bayt örnek (ax, ay, az, gx, gy, gz) | yazılım önerisi, kabul |
| Eşleştirme | HAM `olay_no` = ÖZET `sira_no` | ortak |
| USB çerçevesi | AA 55 + uzunluk + yük + CRC-16/CCITT-FALSE; yerleşik USB (CDC), 115200 | yazılım önerisi, kabul |
| Değişiklik kuralı | yeni alan paketin sonuna eklenir, sürüm artar | donanım ekibi |
| Bayt sırası | little-endian, packed | ortak |
| ADXL375 | 3200 Hz, ±200 g; HAM'de kalibre edilmemiş, ÖZET kalibre değerlerle | madde 1–2 |
| MPU6050 jiro | ±2000 °/s, 1/16,4; ADXL ile senkron değil, son değer tutulur | madde 1, 3 |
| Pencere | 160 + 320 = 480 örnek (50 + 100 ms), 26 parça | madde 5, mevcut kart kodu |
| Tetik | bileşke, ofset düzeltilmiş, yerçekimi dahil; 10 g (doğrulanmalı) | madde 6 |
| Darbe/hareket | kart sınıflandırma yapmaz; eşiği aşan her şey olay | madde 21 |
| Kart hesapları | bileşke, g, yerçekimi çıkarılmaz; HIC15 her örnek adımında, ≤ 15 ms; ek filtre yok | madde 16–18 |
| Yön | kart tepe vektörünü gönderir, açıları bilgisayar hesaplar | madde 19 |
| Filtre | kartta yok; filtre karşılaştırması bilgisayarda | madde 18 |
| Doyma | ADXL375 doyduysa olay en az Sarı gösterilir | donanım README'si |

## İkinci tur kararlar (yazılım ekibinin açık sorularına cevaplar)

| Konu | Karar |
|---|---|
| Δv | ivme **vektörünün** integrali, `|∫(a − a_ref) dt|`, mm/s; `a_ref` = tetik öncesi 160 örneğin ortalaması; aralık: `|a − a_ref|` > ___ g olan kesintisiz bölge |
| Kalibrasyon | açılışta ofset ölçülmez; **sabit** 6 yönlü kalibrasyon, değerler kart koduna ve README'ye yazılır (sürüm 1'de pakette yok) |
| Zaman | HAM'deki 4 bayt `tetik_zamani_us`, ÖZET `zaman_damgasi_us` ile birebir aynı; µs taşması bilgisayarda telafi edilir |
| sira_no | yalnız ÖZET ve DURUM artırır; ardışık olay numaraları arasındaki atlama normaldir |
| HIC15 | sürüm 1'de **0,1 ölçek** (uint16, üst sınır 6553,5) |
| HIC15 penceresi (t₁, t₂) | sürüm 2'de paketin sonuna eklenecek (kart ve bilgisayar farklı HIC bulursa ilk aday) |
| DURUM aralığı | 1 s |
| Seviye eşikleri | hoca ve kaynaklarla belirlenecek; kaynaksız değer yazılmayacak |

## Hâlâ açık

1. **Δv aralık eşiği (___ g):** ilk gerçek/test kayıtlarına bakarak birlikte seçilecek.
2. **Δv ve HIC15 integral yöntemi:** dikdörtgen (örnek toplamı × Δt) mı, yamuk mu? Kart ve
   bilgisayar aynı yöntemi kullanmalı. Öneri: kartta en basit olan **dikdörtgen**, şu kuralla:
   `C[0] = 0`, `C[k] = C[k−1] + a[k−1] × Δt`; [i, j] aralığının integrali `C[j] − C[i]`,
   süresi `(j − i) × Δt`. (HIC15 için "kümülatif toplam" bunu mu kastediyor?)
   Analiz (docs/analiz_ornekleme.md): 3200 Hz'de bu yöntemin HIC15 hatası yarım sinüs ≥ 4 ms
   darbelerde ±%0,4 içinde.
3. **Test türü:** Teyit cevaplarında "düşürme testi" geçiyor. Proje tanımında "sporcu düşürme
   veya sarkaç testi yok" yazıyor. Kastedilen kaskın/sensörün düşürülmesi mi? Hocayla netleşmeli;
   doğrulama planı buna göre yazılacak.

4. **Paket kaybı ve 26 parça:** Bir olay 1 ÖZET + 26 HAM = 27 paket. Paketler birbirinden
   bağımsız kaybolursa olayın eksiksiz gelme olasılığı (1 − p)^27 olur: %1 kayıpta ≈ %76,
   %2 kayıpta ≈ %58. Eksik olayda bağımsız doğrulama yapılamaz. ESP-NOW'un onay/yeniden
   gönderme davranışı ve gerçek kayıp oranı ölçülünce (ESP-NOW testi) şunlardan biri
   gerekebilir: uygulama düzeyinde yeniden gönderme, parçaların iki kez gönderilmesi ya da
   pencerenin kısaltılması.

## Boş değerler ne zaman dolacak

| Değer | Ne zaman (donanım ekibi) |
|---|---|
| MPU6050 okuma/s | MPU6050 testi |
| ADXL375 kalibrasyonu, doyma eşiği | ADXL375 gelince |
| Sensörün kasktaki yeri ve eksen yönleri | kalıcı montaj |
| Test modu eşiği | testlerden önce (ortak karar) |
| Alıcının açılış metni | USB çerçeveli alıcı kodu yazılınca (öneri: 0 satır) |
| Gecikme, menzil, kayıp oranı | ESP-NOW testi ve osiloskop ölçümü |

## Kartın durumu (breadboard testi, 26.11.2026)

Kaynak: donanım ekibinin breadboard testi sonrası değerlendirmesi.

### Sözleşmeye göre durum (28.11.2026 güncellemesi)

Donanım ekibi eksiklerin kodunu yazdı (`09_darbe_verici`, `10_cerceveli_alici`). Bilgisayarda,
kartın taklidiyle doğrulandı; **kartta henüz çalıştırılmadı** (derleme, hesap süresi ve gerçek
kayıp bilinmiyor). Yazılım tarafında bu taklit testleri yeniden çalıştırıldı:
hesap 300 + 300 olayda ÖZET'in 8 sayısal alanında uyuşmazlık 0; uçtan uca (%15 paket, %30 onay
kaybı taklidi) 3 olayın 3'ü 26/26 parça, CRC hatası 0, kart ile Python arasında fark yok.

| Konu | Sözleşme | Kart kodunda (bilgisayarda denendi) | Kartta |
|---|---|---|---|
| USB çıkışı | `AA 55` + uzunluk + yük + CRC | yazıldı; alıcı art arda gelen birebir aynı paketi bir kez iletiyor | denenmedi |
| DURUM (0x02) | 1 s | yazıldı; TEST paketi kaldırıldı, bit4 ayrılmış | denenmedi |
| HAM (0x03) + tetik öncesi tampon | 160 + 320 örnek, 26 parça | 512 örneklik halka tampon; `tetik_zamani_us` var | denenmedi |
| hic15 | ×10, dikdörtgen | `_kart_hesabi` ile aynı döngüler | denenmedi |
| delta_v | vektör integrali, `a_ref` çıkarılarak | ortak tanım, aralık eşiği 2 g (geçici) | denenmedi |
| seviye | tepe 66 / 106 g | yazıldı (yazılım tarafı da aynı kurala geçti) | denenmedi |
| pil_mv | mV | kod hazır; SuperMini'de pil ölçüm devresi yok, bölücü takılana kadar 0 | — |
| zaman_damgasi_us | eşiği ilk aşan örneğin anı | okuma anından FIFO'da bekleyen örnek / 3190 s geri gidiliyor | denenmedi |
| Yeniden gönderme | — | unicast'e geçildi; onaylanmayan paket en çok 3 kez yeniden gönderiliyor | gerçek kayıp ölçülecek |
| Kalibrasyon | sabit, 6 yönlü | şimdilik 20,5 LSB/g, ofset 0 (iki tarafta aynı) | 6 yönlü kalibrasyon bekleniyor |

**Yeni sınırlama — tetiğin kapalı kaldığı süre:** Pencere dolduktan sonra hesap ve 27 paketin
gönderimi bitene kadar yeni tetik kapalı. Taklitte bu süre olay başına ≈ 54–65 ms, yani tetikten
sonra toplam ≈ 155–165 ms yeni darbe algılanamıyor; ilk darbeden 150 ms sonra gelen ikinci darbe
kaçtı. Kombinasyon vuruşlarını etkileyebilir; kart her olayda bu süreyi yazıyor, kartta ölçülünce
karar verilecek.

**"9 vuruş 10 olay" konusu:** Önerdiğimiz "100 ms içindeki ikinci aşım aynı olaya dahil" kuralı
bunu çözmüyor; kart zaten böyle çalışıyordu ve logdaki en kısa olay aralığı 203 ms. Fazladan olay
ya gerçek bir vuruş ya da 200 ms'den sonra gelen bir sekme; aralıklı vuruşlarla kontrollü bir
testle ayrılacak.

**Yazılım tarafında eklenen güvenlik:** Birleştirici, son kapanan 64 olayın numarasını tutuyor;
bunlara geç gelen kopya parçalar yeni olay açmıyor, `gec_kopya` sayacında sayılıyor.

### Kartta ilk çalıştırma (4 Aralık 2026, donanım ekibinin Hafta 6 belgesi)

- `09_darbe_verici` ve `10_cerceveli_alici` derlendi ve kartlarda çalıştı; kalemle 10 vuruşta 10/10
  olay 26/26 HAM parçayla geldi, CRC hatası 0, olay paketlerinde yeniden gönderim 0.
- Kartta hesap süresi 133,7–192,3 ms; tetiğin kapalı kaldığı süre (hesap + 27 paket)
  **242,5–302,6 ms** (bilgisayar taklidindeki ≈ 55–65 ms'den çok uzun). Kombinasyon vuruşları için
  önemli; azaltılması donanım ekibinin gündeminde.
- 6 yönlü kalibrasyon yapıldı; sabitler README'de, iki tarafta aynı.
- Protokol sürüm 2: ÖZET 38 bayt (sona 9 bayt MPU karşılaştırma alanı). Not: donanım README'sinin
  DURUM ve HAM tablolarında `protokol_surumu` "1" yazıyor, kod ise bütün paketlerde 2 gönderiyor;
  bu yazılım ikisini de okuyor.

### Ölçülenler

| Ölçüm | Değer | Etkisi |
|---|---|---|
| ADXL375 gerçek okuma hızı | 3187,8–3191,2 örnek/s (3200'e ayarlı), FIFO taşması yok | Hesaplar 3200 Hz varsayıyor; süreler ≈ %0,3 kısa hesaplanır, HIC15 ve Δv ≈ %0,3 düşük çıkar. Kart da 3200 kullanıyorsa kart–bilgisayar karşılaştırmasını etkilemez |
| ADXL375 durağan gürültü (7 Aralık, 60 s, 3192 örnek/s, FIFO taşması 0) | MPU6050 **açıkken** (kartın çalışma koşulu) std X/Y/Z = 4,69 / 4,97 / 6,78 LSB = 0,235 / 0,255 / 0,340 g. MPU6050 kapalıyken ≈ 3 kat yüksek (13,61 / 14,30 / 20,35 LSB); Hafta 5'teki yüksek gürültü bu koşuldaymış, nedeni bilinmiyor. Ortalama X/Y/Z = −0,07 / −0,08 / 0,99 g | Simülatörün gürültüsü 0,2 g varsayımından ölçülen değerlere güncellendi (`simulator.GURULTU_G`). Sentetik ayrım sonuçları değişmedi (duyarlılık %100, yanlış alarm %0). Kaynak: donanım deposu `data/hafta6_gurultu/gurultu_3200hz_mpu_acik.csv`, `araclar/gurultu_analiz.py` |
| MPU6050 okuma hızı | 991,8–994,8 okuma/s, hata 0 | Simülatördeki 1 kHz varsayımıyla uyumlu |
| ESP-NOW kaybı | kalabalık ortamda, ≈ 20 cm: 1000 paketin 24'ünün yankısı gelmedi (gidiş-dönüş %2,4); 24'ün 20'si ≈ 5 s içinde tek patlama. Sensörsüz kontrol: %0,4 | Bir olay 27 paket. Kayıplar öbek hâlinde geldiği için bir patlama tüm olayı götürür. Öneri: kart, ESP-NOW gönderim geri bildirimine göre başarısız parçayı yeniden göndersin |
| Tetik | denenen kodda 10 g; yeni kodda 8 g (denenmedi). Kalemle 9 vuruş 10 olay üretti | Bir vuruşun iki olay üretmesi, sözleşmedeki "tetikten sonraki 100 ms içindeki ikinci aşım aynı olaya dahil" kuralıyla önlenmeli |
| Canlı deneme (10 Aralık, bu yazılımla, COM6) | 10 vuruş → 10 olay; 26/26 parça, CRC 0, kayıp sira_no 0; kart–PC farkı çözünürlük düzeyinde | Önceki "9 vuruş 10 olay" bu kodda tekrarlanmadı. DURUM'da pil 0 mV geldi (verici USB'den beslendi): pil ölçümü kartta var mı, donanım ekibine soruldu |
| Kalemle vuruş tepesi | 10,19–23,77 g | "Darbe değil" sınıfının tetiği geçebildiğini doğruluyor (protokolde 4. blok) |

## Raporda belirtilecek sınırlamalar

- Jiro değeri ADXL375 hızında değil, I2C okuma hızında yenilenir; tepe açısal hız bu hızla sınırlıdır.
- Kartın tepe ivmesi yerçekimini içerir (bileşke, 1 g çıkarılmaz).
- HIC15 pakette 0,1 çözünürlüklüdür.
- Δv hesabında darbe sırasında yerçekimi düzeltilmez (≈ g × darbe süresi).
- ADXL375 duyarlılık toleransı ≈ ±%10; kalibrasyon azaltır ama sıfırlamaz.
- Ofset sıcaklıkla ≈ ±10 mg/°C kayar; sabit kalibrasyon bu kaymayı izlemez.
