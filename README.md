# Dövüş Sporları İçin Giyilebilir Darbe Ölçer — Sinyal İşleme ve Karar Destek Alt Sistemi

> **Bu bir teşhis aracı değildir.** Sistem, kaska gelen darbenin ölçülen şiddetine dayalı bir
> **risk göstergesi** üretir. Beyin sarsıntısı tanısı koymaz.

## Konu

Boks kaskındaki sensör kartından gelen darbe olaylarını okuyup gerçek darbeyi diğer
hareketlerden ayıran, darbenin şiddetini, yönünü ve HIC15 değerini hesaplayarak sağlık ekibine
Yeşil/Sarı/Kırmızı risk uyarısı veren sinyal işleme ve karar destek yazılımı.

## Bitirme raporu ve poster

[docs/Bitirme_Raporu_Yagiz_Efe_Sahin.pdf](docs/Bitirme_Raporu_Yagiz_Efe_Sahin.pdf): KKÜ Bitirme Projesi
şablonunda rapor (Özet, Giriş, Literatür, Materyal ve Yöntem, Bulgular, Tartışma ve Sonuç, Kaynaklar,
Ekler). Bulgular bölümündeki bütün sayılar bu depodaki kayıtlardan `araclar/olcum_ozet.py` ve
`araclar/gecikme_hesapla.py` ile yeniden üretilebilir.

[docs/Bitirme_Posteri_Yagiz_Efe_Sahin.pdf](docs/Bitirme_Posteri_Yagiz_Efe_Sahin.pdf): 70 × 110 cm poster
(KKÜ poster kılavuzu: başlık 60 pt, bölüm başlıkları 40 pt, metin 24 pt, en çok 800 kelime).

## Sistem şeması

![Sistem şeması](docs/sistem_semasi.png)

Kasktaki kart (ESP32-C3 #1) bileşke ivme 10 g'yi aşınca **yalnız o olayı** gönderir: kendi
hesapladığı **özet** (tepe ivme, HIC15, yön, seviye) ve olay penceresinin **ham örnekleri**.
Alıcı kart (ESP32-C3 #2) bunları USB seri port üzerinden bilgisayara iletir; bu depodaki
yazılım o noktadan sonrasını yapar.

## Uygulama

![Uygulamanın ekran görüntüsü](docs/ekran_goruntusu.png)

Simülatörle çalışan bir seanstan görüntü: solda kartın gönderdiği risk seviyesi ve son darbenin
değerleri (altında Python'un bağımsız doğrulaması), ortada son darbenin bileşke ivmesi (mavi
bant: HIC15 penceresi), sağda bağlantı, iletişim sayaçları ve seans özeti, altta darbe listesi.
Başlatmak için: `python calistir.py`.

## Literatür ve özgünlük

Dövüş ve çarpışma sporlarında kafa darbelerini ölçen güncel saha çalışmaları çoğunlukla
ağızlığa yerleştirilmiş ya da kafa bandına takılmış üç eksenli ivmeölçerler kullanıyor ve tepe
doğrusal ivmeyi (Muay Thai'de en yüksek 162,2 g, amigolukta 141 g) ve dönme ivmesini
raporluyor [1, 2]. Bu çalışmalarda olaylar sabit bir eşikle (ör. 8 g ya da 25 g) seçiliyor;
derlemeler ise eşiklerin çalışmadan çalışmaya değiştiğini, darbe tespitinin recall değerinin
kadınlarda %45'e kadar düşebildiğini ve olayların video ile doğrulanması gerektiğini
bildiriyor [1, 3, 4]. Karşılaştırılan dokuz çalışmanın hiçbiri Kafa Travması Kriteri'ni
(HIC) çıktı ölçütü olarak raporlamıyor; en yakın çalışmada ise veriler seanstan sonra cihaz
üreticisinin bulut portalından alınıyor ve sonuçların cihaza özgü olduğu belirtiliyor [1]. Bu proje kask içindeki sensörden gelen olaylarda
HIC15'i hesaplıyor, kartın sonucunu ham veriden bağımsız olarak doğruluyor ve sağlık ekibine
anlık Yeşil/Sarı/Kırmızı uyarı veriyor. Eşiği aşan olayları ikinci bir aşamada darbe ve darbe
değil olarak ayırıp bunu etiketli kümede duyarlılık ve yanlış alarm oranıyla ölçerek,
literatürdeki eşik ve doğrulama boşluğuna da cevap vermeyi amaçlıyor.

Ayrıntılı karşılaştırma tablosu, cevap verilen ve verilemeyen boşluklar:
[docs/literatur_karsilastirma.md](docs/literatur_karsilastirma.md).

**Kaynaklar** (Science AI karşılaştırma tablosundaki çalışmalar; yazar ve DOI: `___`)

1. ___ (2026). Quantifying Head Impacts in Elite Muay Thai: A Case Study Using Instrumented Mouthguards. *Sports*. DOI: ___
2. ___ (2026). Head impacts in university-level varsity cheerleading athletes: an exploratory study. *Frontiers in Sports and Active Living*. DOI: ___
3. ___ (2025). Methods for Capturing and Quantifying Contact Events in Collision Sports. *Sports*. DOI: ___
4. ___ (2026). Instrumented Mouthguards in Women's Rugby League: Quantifying the Incidence and Probability of Head Acceleration Events at Group and Individual Levels. *Sports Medicine*. DOI: ___

## Kapsam

### Kapsam içi — benim alt sistemim (bu depo)

| İş | Durum |
|---|---|
| USB seri porttan paketleri okuma, olayları birleştirme, kayıp/CRC sayaçları (sözleşmenin tüketici tarafı) | yapıldı |
| Simülatör: gerçek kartla aynı baytları üreten sahte veri kaynağı | yapıldı |
| Tepe ivme, yön, Δv, darbe süresi ve HIC15'in ham veriden **bağımsız** hesabı; kartın sonucuyla karşılaştırma | yapıldı |
| Örnekleme hızı ve sensör kırpılmasının HIC15'e etkisinin analizi | yapıldı |
| Uyarı arayüzü: Yeşil/Sarı/Kırmızı gösterge, son darbe grafiği, seans özeti, etiketleme, CSV kaydı | yapıldı |
| Simülatörde darbe olmayan olaylar ve 20 örneklik etiketli test kümesi | yapıldı |
| Ham verinin filtrelenmesi (sıfır fazlı alçak geçiren; 500 / 1000 Hz karşılaştırması Python'da) | ilk sürüm |
| **Darbe / darbe değil ayrımı** (kart ayrım yapmıyor; eşiği aşan her olayı gönderiyor) | ilk sürüm, yalnız simülatörde sınandı |

### Kapsam dışı — arkadaşımın alt sistemi (donanım ve gömülü yazılım)

- Sensörler (ADXL375, MPU6050), okunmaları ve kalibrasyonu
- Tetik, olay penceresi ve kartın kendi hesapları (tepe, HIC15, Δv, seviye)
- ESP-NOW iletimi, alıcı kart ve USB çerçevesinin üretilmesi
- Pil, kutu ve kaska montaj

Bu depo arkadaşımın kodunu içermez; iki alt sistem yalnızca aşağıdaki
*Arayüz sözleşmesi* üzerinden birleşir.

### Kimsenin kapsamında olmayan

- Tıbbi teşhis. Sistem beyin sarsıntısı tanısı koymaz; darbe şiddetine dayalı risk göstergesidir.

## Başarı ölçütleri

Hedefler **öneridir**; danışmanla kesinleştirilecek. Dayanağı olmayan hedef `___` bırakıldı.

| Ölçüt | Nasıl ölçülür | Önerilen hedef |
|---|---|---|
| **Darbe tespit duyarlılığı** | Gerçek etiketli kayıtta (bkz. *Kayıt protokolü*) planlanan darbelerin yazılım tarafından darbe olarak sınıflandırılma oranı: DP / (DP + YN). Kartın tetiği hiç gelmeyen darbeler de YN sayılır. | **en az %69**, ve 30 darbelik kayıtta %95 güven aralığının alt sınırı da %69'un üzerinde olmalı (bu, 30 darbeden en az 26'sının doğru bulunması demek) |
| **Yanlış alarm oranı** | Aynı kayıtta "darbe değil" olayların yanlışlıkla darbe sayılma oranı: YP / (YP + DN) | en çok % ___ |
| **Uyarı gecikmesi** | Olayın son paketinin bilgisayara ulaştığı an ile risk renginin ekranda güncellendiği an arasındaki süre; kod içi zaman damgasıyla, en az ___ olay üzerinden ortanca ve en kötü değer | yazılım payı en çok ___ ms; uçtan uca (kask → ekran) en çok **200 ms** |

DP: doğru pozitif, YN: yanlış negatif, YP: yanlış pozitif, DN: doğru negatif.

**Hedeflerin dayanağı** (literatür tablosu: *Literatür ve özgünlük*):

- **Duyarlılık ≥ %69:** Literatür tablosundaki derleme [3], giyilebilir MEMS sistemlerinde
  temas olaylarını yakalama oranını (recall) erkek sporcularda %69, kadınlarda %45 olarak
  bildiriyor. Öneri, mevcut sistemlerin bildirilen en iyi değerinin altında kalmamak. Örnek
  sayısı da buna göre seçildi: 10 darbeyle %69'u kanıtlamak için 10'unun da doğru bulunması
  gerekir (Clopper–Pearson alt sınırı ≈ %69); kayıt protokolündeki 30 darbede en az 26 doğru
  yeterlidir (alt sınır ≈ %69,3).
- **Yanlış alarm: `___`.** Tablodaki çalışmaların hiçbiri yanlış alarm oranı bildirmiyor;
  [3] yalnızca eşiklerin cinsiyete ve mevkiye göre değiştiğini söylüyor. Kaynak bulunana ya
  da danışmanla karar verilene kadar boş bırakıldı.
- **Seviye sınırları (Yeşil / Sarı / Kırmızı):** tepe doğrusal ivme **≥ 66 g Sarı, > 106 g
  Kırmızı.** Muay Thai çalışması [1], başka bir çalışmaya dayanarak 66 / 82 / 106 g'yi hafif
  travmatik beyin hasarı olasılığının %25 / %50 / %80'ine karşılık gelen çapalar olarak
  kullanıyor ve bunların tanı sınırı değil, risk çerçevesi olduğunu vurguluyor (donanım
  ekibinin README'sinden aktarıldı; özgün makale henüz okunmadı). Kart ve bilgisayar aynı
  kuralı kullanıyor; danışman onayı bekleniyor.
- **Gecikme:** Literatür tablosunda gecikme değeri yok; en yakın çalışma [1] verileri seanstan
  sonra alıyor. Uçtan uca 200 ms, literatür değil, **ekibin kendi tasarım hedefidir**
  (arkadaşımın README'si, "5. Kablosuz paket sözleşmesi": "hedef uçtan uca gecikme ≤ 200 ms").
  Bu bütçeden yazılımın payı, kablosuz iletim süresi ölçüldükten sonra belirlenecek (`___`).

### Ek doğrulama ölçütleri

| Ölçüt | Nasıl ölçülür | Hedef |
|---|---|---|
| Bağımsız hesabın doğruluğu | Sonucu elle hesaplanabilen sentetik darbelerde (dikdörtgen, yarım sinüs, üçgen) HIC15'in analitik değerden farkı (`tests/test_hesap.py`) | en çok % ___ |
| Kart–bilgisayar uyumu | Kartın HIC15/tepe sonucu ile bağımsız hesap arasındaki fark; nedeni açıklanır | en çok % ___ |
| İletişim güvenilirliği | Seans boyunca eksik olay oranı (sayaçlar arayüzde ve `_seans.csv`'de) | en çok % ___ |

### Bilinen sınırlamalar

- HIC15 tek başına sarsıntıyı öngörmek için yeterli bir ölçüt değildir; dönme hareketini
  (açısal ivme/hız) hesaba katmaz. Boksa özel, doğrulanmış tek bir HIC eşiği yoktur. Risk
  eşikleri bu yüzden kodda sabit değildir; ayar dosyasından okunur ve kaynağıyla birlikte
  raporda gerekçelendirilir.
- Kaskın ölçtüğü ivme, kafanın kendi ivmesiyle aynı değildir (kask ile kafa arasında
  boşluk/köpük vardır).
- Δv hesabında darbe sırasında yerçekimi düzeltilmez (≈ g × darbe süresi kadar hata; 10 ms'de ≈ 0,1 m/s).
- ADXL375 duyarlılık toleransı ≈ ±%10 (veri sayfası); kalibrasyon bu hatayı azaltır ama sıfırlamaz.
  Ofset sıcaklıkla ≈ ±10 mg/°C kayar; sabit kalibrasyon bu kaymayı izlemez.
- Jiro değeri ADXL375 hızında değil, MPU6050'nin I2C okuma hızında yenilenir.
- Referans ölçüm cihazı yoktur; doğrulama sonucu elle hesaplanabilen sentetik darbeler, kartın
  hesabının ham veriden bağımsız olarak yeniden yapılması ve etiketli kayıtlarla yapılır.

---

## Arayüz sözleşmesi (protokol sürümü 1 — ortak)

> Bu bölüm donanım ekibiyle **ortak** sözleşmedir; iki taraf da bayt bayt buna uyar.
> ÖZET (0x01) ve DURUM (0x02): donanım ekibinin README'si "5. Kablosuz paket sözleşmesi".
> HAM (0x03) ve USB çerçevesi: yazılım ekibinin önerisi, donanım ekibi kabul etti.
> Karar geçmişi ve açık sorular: [docs/donanim_kararlari.md](docs/donanim_kararlari.md).
> Çalışan hali: `src/darbe/protokol.py`, testleri: `tests/test_protokol.py`. `___` = henüz belirlenmedi.

### Genel kurallar

- Bayt sırası **little-endian**; yapılar `__attribute__((packed))`, dolgu baytı yok.
- **Her paketin 1. baytı `protokol_surumu`, 2. baytı `paket_tipi`.**
- **Sürüm kuralı:** yeni alan gerekirse paketin **sonuna** eklenir ve `protokol_surumu` artar.
  Bilgisayar, tanıdığından yeni sürümdeki paketin bildiği kısmını okur, fazlasını saklar.
- Tüm ölçekler tasarım tercihidir, ölçüm sonucu değildir.
- Kart **yalnız tetiklendiğinde** olay gönderir (1 ÖZET + 26 HAM parça). Arada periyodik DURUM
  gönderir (**1 s**). Kart "hareket" sınıflandırması yapmaz.
- `zaman_damgasi_us`: vericinin açılıştan beri saydığı µs; 2³² µs ≈ 71,6 dakikada sıfıra döner.
  Bilgisayar, ardışık paketlerde zamanın geri gittiğini görünce bunu düzeltir (taşma telafisi).
  Olaylar zamanla değil `sira_no`/`olay_no` ile eşleştirilir.

| `paket_tipi` | Paket | Boyut |
|---|---|---|
| 0x01 | Darbe olayı (ÖZET) | 29 bayt |
| 0x02 | Durum (periyodik) | 12 bayt |
| 0x03 | HAM parça | 13 + n × 12 bayt (n ≤ 19) |

### Sürüm 1 için sabitler (pakette gönderilmez; değişirse sürüm artar)

| Parametre | Değer | Not |
|---|---|---|
| ADXL375 | ±200 g, SPI, **3200 Hz** | HAM'de ham LSB, **kalibrasyon uygulanmaz**. Breadboard testinde ölçülen: 3187,8–3191,2 örnek/s, FIFO taşması yok |
| ADXL375 kalibrasyonu | eksen başına ofset ve duyarlılık: ___ | **sabit kalibrasyon**: her sensör 6 yönlü kalibrasyonla bir kez ölçülür, değerler kartın koduna ve buraya yazılır; açılışta ofset ölçümü yapılmaz. **Ölçülen sabitler (6 yönlü statik kalibrasyon, donanım ekibi):** ofset X/Y/Z = 6,96 / 9,40 / −7,55 LSB; duyarlılık X/Y/Z = 19,946 / 19,451 / 19,908 LSB/g (veri sayfası aralığı 18,4–22,6 LSB/g). Kart (`09_darbe_verici`) ve bu yazılım (`hesap.Kalibrasyon`) aynı sayıları kullanır |
| MPU6050 jiro | ±2000 °/s, 1/16,4 °/s/LSB, I2C | ADXL ile senkron değil; her örneğe **son okunan jiro değeri** konur, ardışık örneklerde tekrar eder |
| Olay penceresi | tetikten önce **160** + sonra **320** = **480 örnek** (50 + 100 ms) | 26 HAM parça |
| Tetik | bileşke ≥ **10 g** (denenen kod); yeni kodda 8 g, henüz denenmedi. Ofset düzeltilmiş, yerçekimi dahil | test modu eşiği: ___ g |
| Aynı pencerede ikinci darbe | tetikten sonraki 100 ms içindeki ikinci aşım aynı olaya dahil | |
| Eksen takımı | sensör ekseni (kartın üstünde basılı); kafaya göre yönü ___ | montajdan sonra |

### Katman 1 — USB çerçevesi (alıcı kart → bilgisayar)

| Bayt | Alan | Tür | Açıklama |
|---|---|---|---|
| 0–1 | `sync` | 2 × uint8 | `0xAA 0x55` |
| 2–3 | `uzunluk` | uint16 | yük uzunluğu (bayt), 1…250 |
| 4… | `yuk` | bayt dizisi | ESP-NOW'dan gelen paket, **değiştirilmeden** |
| son 2 | `crc` | uint16 | CRC-16/CCITT-FALSE (poly 0x1021, başlangıç 0xFFFF), `uzunluk` + `yuk` üzerinden |

- CRC kontrol değeri: `"123456789"` → `0x29B1`.
- ESP32-C3 yerleşik USB (CDC); baud fiilen önemsiz, 115200. COM numarası bilgisayara göre değişir.
- Alıcının açılışta bastığı metin satırları (___ satır) ayrıştırıcı tarafından atlanır ve sayılır.

### 0x01 Darbe olayı (ÖZET) — 29 bayt

| Alan | Bayt | Tür | Birim | Açıklama |
|---|---|---|---|---|
| `protokol_surumu` | 1 | uint8 | — | ilk sürüm: 1 |
| `paket_tipi` | 1 | uint8 | — | 0x01 |
| `cihaz_id` | 1 | uint8 | — | sensör düğümü numarası |
| `sira_no` | 2 | uint16 | — | her ÖZET/DURUM paketinde 1 artar (ortak sayaç; HAM artırmaz); HAM'deki `olay_no` ile aynı değer. Ardışık olayların numaraları arasında atlama normaldir (aradaki DURUM'lar) |
| `zaman_damgasi_us` | 4 | uint32 | µs | tetik anı (eşiğin ilk aşıldığı örnek) |
| `tepe_ivme_bilesik` | 2 | uint16 | 0,01 g | √(x²+y²+z²) tepe değeri, ADXL375 |
| `tepe_ivme_x`, `_y`, `_z` | 3 × 2 | int16 | 0,01 g | tepe anındaki eksen değerleri |
| `tepe_acisal_hiz` | 2 | uint16 | 0,1 °/s | bileşke açısal hız tepe değeri, MPU6050 |
| `darbe_suresi_us` | 2 | uint16 | µs | bileşkenin eşik üstünde kaldığı süre |
| `delta_v` | 2 | uint16 | mm/s | darbe sırasındaki hız değişimi (tanım aşağıda) |
| `hic15` | 2 | uint16 | 0,1 | HIC15 × 10 (ör. 425 → 42,5; üst sınır 6553,5) |
| `seviye` | 1 | uint8 | — | 0 Yeşil, 1 Sarı, 2 Kırmızı; tepe ivmeye göre: Sarı ≥ 66 g, Kırmızı > 106 g (öneri, danışman onayı bekliyor; dayanak *Başarı ölçütleri* altında) |
| `bayraklar` | 1 | uint8 | bit | bit0 ADXL375 doydu, bit1 MPU6050 doydu, bit2 düşük pil, bit3 tampon taştı, bit4–7 ayrılmış (kartın geçici TEST paketi bit4'ü kullanıyor; DURUM paketi gelince kaldırılacak) |
| `pil_mv` | 2 | uint16 | mV | pil gerilimi |

**Sürüm 2 (38 bayt):** Donanım ekibi, düşürme denemesinde iki sensörü karşılaştırmak için ÖZET'in
**sonuna** 9 bayt ekledi ve sürümü 2 yaptı: `adxl_tepe_ornek` (uint16, tepe bileşkenin pencere
içindeki sırası), `mpu_tepe_ivme` (uint16, 0,01 g, MPU6050 ivme bileşkesi tepesi, ±16 g),
`mpu_tepe_dt_us` (int32, MPU tepesinin okunduğu an − `zaman_damgasi_us`), `mpu_bayrak` (uint8,
bit0 MPU ivmesi doydu, bit1 pencerede MPU örneği yok). Bu yazılım ilk 29 baytı aynen okur, ekleri
ayrıca çözüp CSV'ye yazar (`kart_mpu_*` sütunları). Sürüm 2'de DURUM ve HAM'in alanları
değişmedi, yalnızca ilk baytları 2'dir.

ADXL375 doyduysa (bit0) tepe değer ve HIC15 gerçek değerin altında kalır; bu olaylar **en az
Sarı** gösterilir. Azimut/yükseklik açısını bilgisayar tepe vektöründen hesaplar:
`azimut = atan2(y, x)`, `yukseklik = atan2(z, √(x² + y²))` (sensör ekseninde).

### 0x02 Durum (periyodik) — 12 bayt

| Alan | Bayt | Tür | Birim | Açıklama |
|---|---|---|---|---|
| `protokol_surumu` | 1 | uint8 | — | 1 |
| `paket_tipi` | 1 | uint8 | — | 0x02 |
| `cihaz_id` | 1 | uint8 | — | |
| `sira_no` | 2 | uint16 | — | olay paketleriyle aynı sayaç |
| `zaman_damgasi_us` | 4 | uint32 | µs | gönderim anı |
| `pil_mv` | 2 | uint16 | mV | |
| `bayraklar` | 1 | uint8 | bit | olay paketiyle aynı tanım |

### 0x03 HAM parça — 13 bayt başlık + n × 12 bayt örnek

| Alan | Bayt | Tür | Birim | Açıklama |
|---|---|---|---|---|
| `protokol_surumu` | 1 | uint8 | — | 1 |
| `paket_tipi` | 1 | uint8 | — | 0x03 |
| `olay_no` | 2 | uint16 | — | ait olduğu ÖZET'in `sira_no`'su |
| `parca_no` | 1 | uint8 | — | 0'dan başlar |
| `parca_toplam` | 1 | uint8 | adet | 26 |
| `ilk_ornek_no` | 2 | uint16 | — | bu parçadaki ilk örneğin olay içindeki sırası (0…479) |
| `n` | 1 | uint8 | adet | bu parçadaki örnek sayısı (1…19) |
| `tetik_zamani_us` | 4 | uint32 | µs | ÖZET'teki `zaman_damgasi_us` ile **birebir aynı** değer |
| **her örnek:** `ax, ay, az` | 3 × 2 | int16 | LSB | ADXL375 ham (kalibre edilmemiş) |
| **her örnek:** `gx, gy, gz` | 3 × 2 | int16 | LSB | MPU6050 jiro, tutulmuş son değer |

19 örnek ile 13 + 19 × 12 = 241 bayt (≤ 250). Örnek zamanı:
`t_ms = (ornek_no − 160) / 3200 × 1000` (tetik anı = 0).

### Olay birleştirme (bilgisayar tarafı)

- ÖZET ve aynı numaralı tüm HAM parçaları gelince olay **tamam** sayılır; geliş sırası önemsiz.
- 1 s içinde (varsayım) tamamlanmayan olay **eksik** işaretlenir. Eksik olayda bağımsız doğrulama
  yapılmaz; ÖZET geldiyse kartın sonucu "doğrulanmamış" etiketiyle gösterilir.
- ÖZET ve DURUM'un ortak `sira_no` sayacındaki boşluklar **kayıp paket** olarak sayılır
  (16 bit taşma ve kart yeniden başlaması kayıp sayılmaz).

### Hesap yöntemi (kart ve bilgisayar aynı tanımı kullanır)

| Büyüklük | Tanım |
|---|---|
| Bileşke ivme | `√(ax² + ay² + az²)`, kalibre, g, **yerçekimi çıkarılmaz** |
| Tepe ivme | olay penceresindeki en büyük bileşke |
| HIC15 | bileşke ivmeden (g), t₂ − t₁ ≤ 15 ms olan tüm aralıklarda `(t₂−t₁)·[ort. ivme]^2,5` değerinin en büyüğü, her örnek adımında; pakette 0,1 çözünürlükle |
| Darbe süresi | bileşkenin tetik eşiğinin üstünde kaldığı süre |
| Δv | `Δv = | ∫ (a(t) − a_ref) dt |`, **ivme vektörünün** integrali (bileşkenin değil), sonuç vektörün büyüklüğü, mm/s. `a_ref` = tetikten önceki 160 örneğin ortalama vektörü (ofset + duruştaki yerçekimi). Aralık: tetik etrafında `|a − a_ref|` değerinin ___ g üstünde kaldığı kesintisiz bölge. İntegral yöntemi (dikdörtgen/yamuk): ___ |
| İntegral yöntemi | **dikdörtgen** (kümülatif toplam): `C[k] = C[k−1] + a[k−1]·Δt`; bilgisayarın kartla karşılaştırma hesabı da bunu kullanır. Yamuk yöntem yalnız örnekleme analizinde (analitik değere göre doğruluk için) kullanılır. Kartın kuralı teyit edilecek |
| Filtre | kartta yok (yalnız sensörün iç filtresi, ≈ ODR/2 = 1600 Hz). Kartla karşılaştırma **filtresiz**; filtreli hesaplar yalnız bilgisayarda analiz amaçlı |
| Seviye | tepe ivme > 106 g → Kırmızı, ≥ 66 g → Sarı, aksi Yeşil; ADXL375 doyduysa en az Sarı. Bilgisayar aynı kuralla yeniden hesaplayıp karşılaştırır (`hesap.seviye_tepe`) |

---

### Uyum tablosu: arkadaşımın paket sözleşmesi ↔ benim giriş biçimim

Sol taraf arkadaşımın README'sindeki "5. Kablosuz paket sözleşmesi" ve ortak kararlar; sağ
taraf benim kodumun beklediği biçim (`src/darbe/protokol.py`). Bayt yerleşimi
`tests/test_protokol.py` içindeki `*_bayt_yerlesimi_*` testleriyle otomatik denetlenir.

> Not: Proje şablonunda alt sistem sınırı "BLE paket sözleşmesi" olarak geçiyor. Ekip kablosuz
> yöntem olarak **ESP-NOW** seçti (gerekçesi arkadaşımın README'sinde). Benim yazılımım kablosuz
> paketi alıcı kart üzerinden **USB seri port** ile alır; sınır yine aynı paket sözleşmesidir.

**Genel**

| Konu | Arkadaşımın sözleşmesi | Benim giriş biçimim | Uyuşuyor mu |
|---|---|---|---|
| Kablosuz yöntem | ESP-NOW, ≤ 250 bayt | ESP-NOW yükü alıcıdan değiştirilmeden gelir | evet |
| Bilgisayara iletim | alıcı şu an metin satırları basıyor | `AA 55` + uzunluk + yük + CRC-16 çerçevesi | **hayır, karar alındı** — alıcı çerçeveye geçecek (arkadaşım) |
| Bayt sırası, dolgu | little-endian, packed | `struct` biçimleri `<` (little-endian, dolgusuz) | evet |
| Paket başı | 1. bayt sürüm, 2. bayt tip | `veri[0]` sürüm, `veri[1]` tip | evet |
| Örnekleme hızı | ADXL375 3200 Hz; pakette yok | sabit `ORNEKLEME_HZ = 3200` | evet |
| Olay penceresi | 160 + 320 = 480 örnek | `ON_TETIK_ORNEK = 160`, `TOPLAM_ORNEK = 480` | evet |
| Kalibrasyon | sabit 6 yönlü kalibrasyon, ölçüldü | `Kalibrasyon` varsayılanı = kartın sabitleri | evet |
| Yeni alan kuralı | paketin sonuna eklenir, sürüm artar | yeni sürümde fazla baytlar `ek_baytlar` olarak saklanır | evet |

**0x01 ÖZET (29 bayt)** — kodda `struct "<BBBHIHhhhHHHHBBH"`

| Alan | Birim | Bayt (konum) | Arkadaşımın sözleşmesi | Benim alanım | Uyuşuyor mu |
|---|---|---|---|---|---|
| `protokol_surumu` | — | 1 (0) | uint8 | `surum` | evet |
| `paket_tipi` | — | 1 (1) | uint8, 0x01 | `TIP_OZET = 0x01` | evet |
| `cihaz_id` | — | 1 (2) | uint8 | `cihaz_id` | evet |
| `sira_no` | — | 2 (3) | uint16, ÖZET+DURUM ortak sayaç | `sira_no` + kayıp sayacı | evet |
| `zaman_damgasi_us` | µs | 4 (5) | uint32 | `zaman_damgasi_us` | evet |
| `tepe_ivme_bilesik` | 0,01 g | 2 (9) | uint16 | `tepe_ivme_bilesik_cg` | evet |
| `tepe_ivme_x/y/z` | 0,01 g | 3 × 2 (11) | int16 | `tepe_ivme_x_cg` … `_z_cg` | evet |
| `tepe_acisal_hiz` | 0,1 °/s | 2 (17) | uint16 | `tepe_acisal_hiz_ddps` | evet |
| `darbe_suresi_us` | µs | 2 (19) | uint16 | `darbe_suresi_us` | evet |
| `delta_v` | mm/s | 2 (21) | uint16 | `delta_v_mm_s` | evet (aralık eşiği ve integral yöntemi ___) |
| `hic15` | 0,1 | 2 (23) | uint16, **0,1 ölçek** | `hic15_x10` | **evet, karar alındı** — arkadaşımın README'sinde "birimsiz" yazıyor, 0,1 ölçek olarak güncellenecek |
| `seviye` | — | 1 (25) | uint8, tepe 66 / 106 g | `seviye`, `seviye_tepe` | evet |
| `bayraklar` | bit | 1 (26) | bit0–3 | bit0–3 hepsi arayüzde uyarı olarak gösterilir | evet |
| `pil_mv` | mV | 2 (27) | uint16 | `pil_mv` | evet |

**0x02 DURUM (12 bayt)** — kodda `struct "<BBBHIHB"`

| Alan | Birim | Bayt (konum) | Arkadaşımın sözleşmesi | Benim alanım | Uyuşuyor mu |
|---|---|---|---|---|---|
| `protokol_surumu`, `paket_tipi` | — | 1 + 1 (0) | uint8, 0x02 | `surum`, `TIP_DURUM` | evet |
| `cihaz_id` | — | 1 (2) | uint8 | `cihaz_id` | evet |
| `sira_no` | — | 2 (3) | uint16 | `sira_no` | evet |
| `zaman_damgasi_us` | µs | 4 (5) | uint32 | `zaman_damgasi_us` | evet |
| `pil_mv` | mV | 2 (9) | uint16 | `pil_mv` | evet |
| `bayraklar` | bit | 1 (11) | uint8 | `bayraklar` | evet |
| Gönderim aralığı | s | — | 1 s | 2,5 s sessizlikte "bağlantı yok" | evet |

**0x03 HAM parça (13 + n × 12 bayt)** — kodda `struct "<BBHBBHBI"` + n × `"<6h"`

| Alan | Birim | Bayt (konum) | Arkadaşımın sözleşmesi | Benim alanım | Uyuşuyor mu |
|---|---|---|---|---|---|
| `protokol_surumu`, `paket_tipi` | — | 1 + 1 (0) | uint8, 0x03 | `surum`, `TIP_HAM` | evet |
| `olay_no` | — | 2 (2) | uint16 = ÖZET `sira_no` | `olay_no` | evet |
| `parca_no`, `parca_toplam` | — | 1 + 1 (4) | uint8 | `parca_no`, `parca_toplam` | evet |
| `ilk_ornek_no` | — | 2 (6) | uint16 | `ilk_ornek_no` | evet |
| `n` | adet | 1 (8) | uint8, 1…19 | `len(ornekler)` | evet |
| `tetik_zamani_us` | µs | 4 (9) | uint32, ÖZET ile aynı | `tetik_zamani_us` | **evet, karar alındı** — eski taslakta ms idi |
| `ax, ay, az` | LSB | 3 × 2 | int16, kalibre edilmemiş | ilk 3 değer | evet |
| `gx, gy, gz` | LSB | 3 × 2 | int16, tutulmuş son jiro değeri | son 3 değer | evet |

**Uyuşmayan ya da açık kalan yerler — kim ne yapacak**

| Konu | Kim | Ne yapılacak |
|---|---|---|
| Alıcının USB çıkışı | arkadaşım | metin yerine `AA 55 … CRC` çerçevesi; açılışta metin basmaması önerildi (basarsa benim ayrıştırıcım atlıyor) |
| `hic15` ölçeği ve HAM zamanı | arkadaşım | kendi README'sinin 5. bölümünü kararlara göre güncellemek (0,1 ölçek; `tetik_zamani_us`) |
| Kalibrasyon sabitleri | arkadaşım ölçer, ikimiz yazarız | ADXL375 gelince 6 yönlü kalibrasyon; değerler iki README'ye ve iki koda aynı girilir |
| Δv aralık eşiği, integral yöntemi | ortak | ilk kayıtlara bakarak; öneri: dikdörtgen yöntem |
| Seviye eşikleri | ortak, danışmanla | öneri: tepe 66 / 106 g (Muay Thai çalışması); kart ve benim yazılımım aynı kuralı kullanıyor, danışman onayı bekleniyor |
| Paket kaybı ve 26 parça | ortak | ESP-NOW testinde kayıp oranı ölçülünce gerekirse yeniden gönderme |

Benim tarafımda değişiklik gerekmiyor; kodum ortak sözleşmenin son haline göre yazıldı.

---

## CSV kayıt formatı

- Ayraç `;`, ondalık ayırıcı **virgül**, binlik ayırıcı yok. Türkçe Excel'de doğrudan açılır.
- Kodlama UTF-8 (BOM'lu); **sütun adları yalnız ASCII** (başka araçlarda da sütun adı sorunu çıkmasın diye).
- Sporcu **isimsiz**, kodla tutulur (`S01`, `S02`…). Kod–isim eşleşmesi depoya **konmaz**.
- Bir seans = üç dosya, `data/kayitlar/` içinde:
  `S01_20261114_230000_seans.csv`, `..._olaylar.csv`, `..._ham.csv`

**`_seans.csv`** — iki sütun: `anahtar;deger`. Sporcu kodu, seans türü
(antrenman/sparring/maç), başlangıç–bitiş, veri kaynağı (simülatör / seri port), protokol ve
uygulama sürümü, kullanılan kalibrasyon sabitleri, seviye eşikleri, son pil gerilimi ve
iletişim sayaçları (CRC hatası, kayıp `sira_no`, eksik olay).

**`_olaylar.csv`** — her olay bir satır:

| Sütun | Birim | Açıklama |
|---|---|---|
| `olay_no` | — | ÖZET `sira_no` |
| `pc_zamani` | — | bilgisayar saati, `yyyy-aa-gg ss:dd:ss,fff` |
| `raunt` | — | arayüzden girilen raunt numarası |
| `durum` | — | `tamam` / `eksik` |
| `cihaz_id`, `kart_zaman_us`, `protokol_surumu` | | ÖZET'ten |
| `kart_adxl_tepe_ornek`, `kart_mpu_tepe_g`, `kart_mpu_tepe_dt_ms`, `kart_mpu_bayrak` | —, g, ms, bit | yalnız sürüm 2 paketlerinde dolu |
| `kart_tepe_g`, `kart_vx_g`, `kart_vy_g`, `kart_vz_g` | g | kartın tepe ivmesi ve tepe vektörü |
| `kart_azimut_der`, `kart_yukseklik_der` | ° | kartın vektöründen bilgisayarda hesaplanan yön |
| `kart_tepe_jiro_dps`, `kart_darbe_suresi_ms`, `kart_delta_v_m_s`, `kart_hic15` | | `kart_hic15` 0,1 çözünürlüklü |
| `kart_seviye`, `kart_bayraklar`, `pil_mv` | | |
| `py_darbe_mi`, `py_ayrim_kurali` | — | yazılımın ayrımı: 1 darbe / 0 değil; kararı veren kural (bkz. *Darbe ayrımı*) |
| `py_tepe_g`, `py_vx_g`, `py_vy_g`, `py_vz_g`, `py_azimut_der`, `py_yukseklik_der`, `py_tepe_jiro_dps`, `py_darbe_suresi_ms`, `py_delta_v_m_s`, `py_hic15`, `py_hic_bas_ms`, `py_hic_bit_ms`, `py_seviye` | | Python bağımsız hesabı (eksik olayda boş) |
| `fark_tepe_yuzde`, `fark_hic_yuzde`, `fark_delta_v_yuzde` | % | (kart − Python) / Python × 100 |
| `etiket` | — | elle: `darbe` / `darbe_degil` / boş (doğrulama için) |
| `not` | — | serbest metin |

**`_ham.csv`** — yalnız **tamam** olayların örnekleri:

| Sütun | Birim | Açıklama |
|---|---|---|
| `olay_no`, `ornek_no` | — | |
| `t_ms` | ms | tetik anı = 0; tetik öncesi negatif: (ornek_no − 160) / 3200 × 1000 |
| `ax_lsb`, `ay_lsb`, `az_lsb`, `gx_lsb`, `gy_lsb`, `gz_lsb` | LSB | karttan gelen ham değer (yeniden hesap için) |
| `ax_g`, `ay_g`, `az_g` | g | README'deki kalibrasyon sabitleriyle çevrilmiş |
| `gx_dps`, `gy_dps`, `gz_dps` | °/s | |

---

## Darbe ayrımı

Kart, bileşke ivme 10 g'yi aşan **her** olayı gönderir. Gerçek darbeyi diğer olaylardan
(sensöre dokunma, kaskın düşmesi, sert baş hareketi) ayırmak bu alt sistemin işidir
(`src/darbe/ayrim.py`).

**Yöntem: kural tabanlı.** Her olayın ham ivmesi önce sıfır fazlı alçak geçiren filtreden
geçirilir (`src/darbe/filtre.py`, ilk değer 1000 Hz). Sonra birkaç fiziksel özellik hesaplanır
ve kurallara sırayla bakılır; ilk tutan kural kararı verir:

| Sıra | Kural | Özellik | İlk eşik | Neyi yakalar |
|---|---|---|---|---|
| 1 | Serbest düşme | tetik öncesi ortalama ivmenin büyüklüğü | < 0,5 g | kask başta değil, düşüyor |
| 2 | Çok kısa | ana tepenin yarı-yükseklik genişliği | < 1,5 ms | sensöre vurma, sert yüzeye çarpma |
| 3 | Salınım | yön tutarlılığı = \|∫(a − a_ref) dt\| / ∫\|a − a_ref\| dt | < 0,5 | ileri-geri titreşim |
| 4 | Uzun ve yumuşak | ana tepenin yarı-yükseklik genişliği | > 25 ms | sert baş hareketi |
| 5 | — | hiçbiri tutmadı | — | **darbe** |

Neden makine öğrenmesi değil: 20 örneklik etiketli kümeyle model eğitmek anlamsızdır. Kurallar
ise her kararın gerekçesini tek cümleyle verir (arayüzde ve CSV'de görünür); bir karar destek
sisteminde sağlık ekibi kararın nedenini görebilmelidir.

**Ayrımın sonucu nasıl kullanılıyor:** Risk rengi yine kartın seviyesidir. Yazılım bir olayı
"darbe değil" diye sınıflandırırsa arayüz bunu gerekçesiyle birlikte açıkça yazar, ama rengi
gizlemez: yanlış bir "darbe değil" kararı gerçek bir darbeyi saklamamalıdır. Son karar sağlık
ekibinindir.

**Sonuçlar** (`python araclar\ayrim_degerlendir.py` → [docs/ayrim_sonuclari.md](docs/ayrim_sonuclari.md)):
20 olaylık etiketli kümede ve 399 olaylık rastgele simülatör kümesinde duyarlılık %100, yanlış
alarm %0.

**Bu sonuç ne anlama geliyor, ne anlama gelmiyor:** Simülatördeki darbe olmayan olayları
darbeden ayrışacak biçimde ben tasarladım. Bu yüzden %100 / %0 yalnızca **kodun tüm olay
türlerinde doğru çalıştığını** gösterir; yöntemin gerçek veride başarısını göstermez. O,
gerçek etiketli kayıtlarla ölçülecek (aynı komut `--kayit` ile gerçek kayıtlarda çalışır)
ve eşikler gerekirse orada ayarlanacak.

**Bilinen zayıflık:** Rastgele kümedeki sert baş hareketlerinin yaklaşık yarısı doğru kararı
yanlış nedenle alıyor: "uzun ve yumuşak" yerine "salınım" kuralına düşüyor. Bunun nedeni,
yavaş harekette tetik anının hareketin ortasına denk gelmesi ve tetik öncesi ortalamanın
(a_ref) yerçekimi yerine hareketin bir kısmını içermesi. Gerçek kayıtlarda bu kural yeniden
değerlendirilecek.

## İlk gerçek veri: düşürme denemesi

Donanım ekibi 4 Aralık 2026'da kodları gerçek kartlara yükledi ve breadboard üzerindeki sensör
kartını 10, 20 ve 30 cm'den yumuşak bir yüzeye beşer kez düşürdü (sporcu ya da insan yok; deney
düzeneği danışmanın yönlendirmesiyle). Her düşürmenin kartın ÖZET sonucu ve 480 ham örneği
donanım ekibinin deposunda (`data/hafta6_dusurme`). Bu yazılımın bağımsız hesabı aynı ham
veride çalıştırıldı:

```
python araclar\gercek_dusurme_karsilastir.py <donanım deposu>\data\hafta6_dusurme
```

Sonuçlar: [docs/gercek_dusurme_karsilastirma.md](docs/gercek_dusurme_karsilastirma.md).

- **Kart ↔ bağımsız hesap:** 15 düşürmenin hepsinde tepe ivme, HIC15, Δv ve darbe süresinde fark
  yalnızca paketteki çözünürlük kadar (ör. tepe ivmede ≤ 0,005 g, HIC15'te ≤ 0,05). Bu, simülatör
  dışındaki **ilk gerçek kart–bilgisayar uyumu** ölçümüdür. Önemli bir ders: kalibrasyon sabitleri
  iki tarafta aynı olmadan (bu yazılım önce 20,5 LSB/g ve 0 ofset kullanıyordu) tepe ivmede
  %3–5, HIC15'te %10–17 fark çıkıyordu.
- **Darbe ayrımı gerçek veride beklendiği gibi çalışmadı:** Simülatörde kask düşmesini yakalayan
  "serbest düşme" kuralı (tetik öncesi 50 ms'nin ortalaması < 0,5 g) gerçek düşürmelerde hiç
  tetiklenmedi. Pencerenin başı serbest düşmeyi gösteriyor (çoğu denemede ilk 30 ms ≈ 0,2–0,6 g),
  ama yumuşak yüzeyde çarpma tetikten birkaç ms önce başladığı için pencerenin ortalaması 1–2,5 g'ye
  çıkıyor. Ayrıca bazı düşürmeler, sekme nedeniyle "salınım" kuralına düştü. Bu, simülatörün
  gerçek sinyalleri tam temsil etmediğini doğruluyor; kurallar gerçek etiketli kayıtlarla
  yeniden ayarlanacak (ör. serbest düşmeye pencerenin yalnız ilk kısmında bakmak).
- **Açık soru:** Düşürme denemesindeki olaylar ayrım açısından "darbe" mi "darbe değil" mi
  sayılmalı? Kayıt protokolünde "kaskı bırakma" darbe değil olarak tanımlı; düşürme ise bilinen
  hızla yapılan kontrollü bir çarpma. Bu, danışmanla netleştirilecek.

## İlk gerçek deneme: gerçek kartla uçtan uca (10 Aralık 2026)

Simülatör yerine ilk kez gerçek kartlar kullanıldı. Kart kodlarını donanım ekibi yükledi:
vericide `09_darbe_verici` (tetik 10 g), alıcıda `10_cerceveli_alici`. Alıcı benim bilgisayarıma
USB ile bağlandı (COM6); paketleri bu yazılım işledi. Sensör kartı breadboard üzerinde, masada.
Darbe olarak kalem sapıyla breadboard'un kenarına 10 hafif vuruş yapıldı; insan ya da kask yok.
Gürültü kaydını aynı kartla donanım ekibi kendi bilgisayarında aldı (7 Aralık); analizi bu
yazılımla yapıldı.

```
python araclar\gercek_kart_deneme.py --port COM6 --olay 10 --ad darbe10
python araclar\gurultu_analiz.py data\gercek_kart\gurultu_60s_3200hz_mpu_acik.csv --sure 60
```

Dosyalar (`data/gercek_kart/`): `darbe10_usb_akisi.bin` (alıcıdan gelen bütün baytlar,
işlenmemiş), `darbe10_olaylar.csv`, `darbe10_ham.csv`, `darbe10_sayaclar.csv`,
`gurultu_60s_3200hz_mpu_acik.csv` (ham), `gurultu_60s_3200hz_mpu_acik_ozet.csv`.

### Olaylar: kartın hesabı ve bağımsız hesap

| Olay | Durum | Parça | CRC hatası | Kart seviyesi | Tepe kart (g) | Tepe PC (g) | HIC15 kart | HIC15 PC | Δv kart (m/s) | Δv PC (m/s) | Ayrım |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 36 | tamam | 26/26 | 0 | Yeşil | 17,25 | 17,25 | 0,40 | 0,40 | 0,048 | 0,048 | çok kısa |
| 39 | tamam | 26/26 | 0 | Yeşil | 13,43 | 13,43 | 0,80 | 0,81 | 0,070 | 0,070 | çok kısa |
| 42 | tamam | 26/26 | 0 | Yeşil | 42,53 | 42,53 | 3,70 | 3,69 | 0,047 | 0,047 | çok kısa |
| 45 | tamam | 26/26 | 0 | Yeşil | 43,83 | 43,83 | 4,00 | 4,04 | 0,175 | 0,175 | salınım |
| 48 | tamam | 26/26 | 0 | Yeşil | 45,91 | 45,91 | 4,50 | 4,46 | 0,139 | 0,139 | çok kısa |
| 51 | tamam | 26/26 | 0 | Yeşil | 17,68 | 17,68 | 0,70 | 0,69 | 0,038 | 0,038 | çok kısa |
| 53 | tamam | 26/26 | 0 | Yeşil | 14,49 | 14,49 | 0,70 | 0,66 | 0,090 | 0,090 | çok kısa |
| 56 | tamam | 26/26 | 0 | Yeşil | 23,75 | 23,75 | 2,30 | 2,27 | 0,157 | 0,157 | salınım |
| 59 | tamam | 26/26 | 0 | Yeşil | 44,70 | 44,70 | 6,60 | 6,63 | 0,067 | 0,067 | çok kısa |
| 62 | tamam | 26/26 | 0 | Sarı | 89,54 | 89,54 | 23,70 | 23,71 | 0,159 | 0,159 | çok kısa |

### İletişim ve uyum özeti

| Ölçüm | Sonuç |
|---|---|
| Vuruş / olay | 10 vuruş → 10 olay (kaçan yok, çift olay yok) |
| Tamam / eksik olay | 10 / 0 |
| Çerçeve | geçerli 294, CRC hatası 0, atlanan bayt 0, çözüm hatası 0 |
| Paket | ÖZET 10, DURUM 24, HAM 260 (10 × 26); kayıp sira_no 0, geç kopya 0 |
| Protokol sürümü | 2 (ÖZET 38 bayt) |
| Kart–PC en büyük fark | tepe 0,0044 g · HIC15 0,044 · Δv 0,0004 m/s · süre 0,5 µs |
| Yazılım gecikmesi (en kötü) | 10,4 ms |
| Verici–alıcı mesafesi, ortam | ___ |
| Pil gerilimi (DURUM) | 0 mV: verici USB'den beslendi; pil ölçümü ___ |

### Durağan gürültü (MPU6050 açık, 60 s, 191 530 örnek, 3192,2 örnek/s, FIFO taşması 0)

| Eksen | Ortalama (LSB) | Std (LSB) | Ortalama (g) | Std (g) | Tepe-tepe (g) |
|---|---|---|---|---|---|
| X | 5,59 | 4,693 | −0,0685 | 0,2353 | 3,710 |
| Y | 7,75 | 4,967 | −0,0848 | 0,2554 | 4,010 |
| Z | 12,15 | 6,776 | 0,9896 | 0,3404 | 5,224 |
| Bileşke | — | — | 1,0603 | 0,3215 | en büyük 3,623 g |

### Yorum

- **Kart ↔ bağımsız hesap:** 10 olayın hepsinde fark, paketteki çözünürlüğün yarısından
  küçük (tepe 0,01 g → ≤ 0,005 g; HIC15 0,1 → ≤ 0,05; Δv 1 mm/s → ≤ 0,0005 m/s; süre 1 µs →
  ≤ 0,5 µs). Yani fark yalnız yuvarlamadan geliyor; iki hesap gerçek kartta da aynı sonucu
  veriyor. Bu, düşürme denemesindeki sonucu (bkz. önceki bölüm) canlı akışta doğruluyor.
- **Paket kaybı:** 294 çerçevenin hiçbiri bozuk ya da kayıp değil; 10 olayın 260 HAM parçasının
  hepsi geldi. Ancak örnek küçük (10 olay) ve deneme masada, kısa mesafede yapıldı. Donanım
  ekibi kalabalık ortamda gidiş-dönüş %2,4 kayıp ölçmüştü; kaskın içinde ve ring mesafesinde
  kayıp ayrıca ölçülmeli.
- **Gürültü tetiği tetiklemez:** Durağan kayıtta bileşke ivme 60 s boyunca en çok 3,6 g'ye çıktı;
  tetik eşiği 10 g. Z ortalaması 0,99 g, kalibrasyonun doğru olduğunu gösteriyor; X/Y'de kalan
  ≈ −0,07 / −0,08 g, kalibrasyon artığı ya da masanın eğimi olabilir.
- **Ayrımın gerekliliği:** Kalemle vuruşların hepsi ayrımda "darbe değil" çıktı; kayıt
  protokolünde sensöre tıklama zaten bu sınıftadır. Ama 62 numaralı vuruş 89,54 g'ye ulaştı ve
  kart, seviyeyi yalnız tepe ivmeden verdiği için **Sarı** gösterdi. Ayrım katmanı olmasaydı
  bu bir yanlış alarm olurdu.
- **Tetik:** Önceki denemede kalemle 9 vuruş 10 olay üretmişti; bu denemede 10 vuruş 10 olay
  verdi.

## Ölçüm sonuçları (Adım 6, 10 Aralık 2026)

Kask ve manken düzeneği hazır olmadığı için ölçümler breadboard üzerindeki gerçek kartla yapıldı;
kimse kaskı takmadı, insana darbe yok. Ölçüm bloklarından yapılabilenler: Blok 4 (kalemle tıklama,
"darbe değil") ve Blok 7 (videolu gecikme, kalemle); ayrıca 1 m ve 5 m'de 5'er dakikalık iletişim
kaydı. Darbe blokları (1–3), kaskı bırakma (5) ve baş hareketi (6) kask/manken gerektirdiği için
yapılmadı (`data/olcum/bloklar.csv`). Bütün sayılar şu araçların çıktısıdır:

```
python araclar\gecikme_hesapla.py
python araclar\olcum_ozet.py          (ayrıntı: docs/olcum_sonuclari.md)
```

| Ölçüt | Veri | Sonuç | Hedef | Durum |
|---|---|---|---|---|
| Kart ↔ bağımsız hesap uyumu | 41 gerçek olay | Mutlak fark (ort ± std, en çok): tepe 0,0025 ± 0,0016 g (0,0049); HIC15 0,024 ± 0,015 (0,049); Δv 0,0002 ± 0,0002 m/s (0,0005); süre 0,26 ± 0,25 µs (0,50) | paket çözünürlüğünün yarısı (0,005 g; 0,05; 0,0005 m/s; 0,5 µs) | sağlandı |
| Yanlış alarm (yazılımın ayrımı) | 41 kalem tıklaması | 0/41 = %0,0 (%95 GA %0,0–%8,6); özgüllük %100,0 | % ___ | hedef yok |
| Yanlış alarm (yalnız kartın seviyesi) | aynı 41 tıklama | 4/41 = %9,8 (%95 GA %2,7–%23,1); özgüllük %90,2 | — | karşılaştırma |
| Darbe tespit duyarlılığı (gerçek) | gerçek darbe yok | ___ | ≥ %69 | ölçülemedi |
| Darbe tespit duyarlılığı (sentetik) | 10 darbe + 10 darbe değil | %100,0 (%95 GA %69,2–%100,0); özgüllük %100,0; doğruluk %100,0; F1 1,00 | ≥ %69 | sentetik kümede sağlandı |
| İletişim güvenilirliği | 1468 çerçeve, 30 olay; 1 m ve 5 m (duvarsız) | CRC hatası 0; kayıp 0/1468 (%95 GA üst sınırı %0,3); eksik olay 0/30 | % ___ | hedef yok |
| Uyarı gecikmesi, uçtan uca | 11 vuruş (saatler); 4 vuruş (video) | 372 ± 32 ms, ortanca 361 (336–445); video: ortanca 358 (332–412) | ≤ 200 ms (ekip) | **sağlanmadı** |
| Uyarı gecikmesi, yazılımın payı | 30 olay | 7,7 ± 0,8 ms, en çok 10,4 ms | ___ | hedef yok |
| Durağan gürültü | 60 s, 191 530 örnek | std X/Y/Z 0,2353 / 0,2554 / 0,3404 g; bileşke en çok 3,623 g | tetik eşiğinin (10 g) altında | tetiklemiyor |

**Yorum.** Kart ile bağımsız hesap 41 gerçek olayın hepsinde paket çözünürlüğünün yarısı içinde
kaldı; doğrulama zinciri gerçek kartta da tutarlı. Kalemle yapılan 41 tıklamanın hiçbiri yazılımda
darbe sayılmadı (0/41); yalnız kartın tepe ivmeye dayalı seviyesine güvenilseydi 4/41 yanlış alarm
oluşacaktı, bu da ayrım katmanının katkısını gösteriyor. 1 m ve 5 m'deki 1468 çerçevede paket kaybı
ve CRC hatası görülmedi; ancak ölçüm duvarsız ve sakin bir ortamda yapıldı. Uçtan uca gecikme
ortalama 372 ± 32 ms ile 200 ms hedefini karşılamadı; yazılımın payı yalnız 7,7 ± 0,8 ms olduğundan
gecikmenin büyük kısmı kart tarafındaki veri toplama penceresi ve olay hesabından geliyor. Darbe
tespit duyarlılığı yalnız sentetik kümede ölçülebildi; gerçek darbe verisinde ölçüm, kask ve manken
düzeneği hazır olunca yapılacak.

**Gecikme ölçümünün yöntemi.** Vuruşlar telefonla ağır çekimde kaydedildi; vuruş anı ses kaydındaki
tıkın başlangıcından, ekran anı olayın tabloya geldiği ilk kareden alındı (`data/olcum/gecikme.csv`).
Videonun ilk bölümü 4 kat yavaş, son bölümü normal hızdaydı; oran kartın ve bilgisayarın saatleriyle
denetlendi (3,92–4,07). Ağır çekim bölümünde ses ile görüntü arasında kayma görüldüğü için o bölümün
video süreleri kullanılmadı: 11 vuruşun gecikmesi, kartın tetik zamanı ile bilgisayarın kayıt zamanı
arasındaki farktan hesaplandı ve iki saat arasındaki sabit fark normal hızdaki 4 vuruşun video
ölçümüyle hizalandı.

## Simülatör ve test verisi

Gerçek kart hazır olmadığı için yazılım bir **simülatörle** geliştirildi
(`src/darbe/simulator.py`). Simülatör, alıcı kartın USB'den göndereceği baytların **aynısını**
üretir: saniyede bir DURUM paketi, her olayda 1 ÖZET + 26 HAM parça, hepsi USB çerçevesinde.
Program bu baytları gerçek seri porttan geliyormuş gibi okur; gerçek karta geçiş yalnızca
kaynağın "Simülatör" yerine COM portu seçilmesidir.

Simülatörün içinde kartın hesaplarını yapan ayrı bir kod vardır (kartın C kodu gibi, düz
döngülerle ve dikdörtgen integralle). Böylece simülatörde de "kartın sonucu" ile "bilgisayarın
bağımsız hesabı" iki ayrı uygulamadır.

### Üretilen olaylar

Tüm biçimler ve aralıklar **simülasyon varsayımıdır**, ölçüm ya da literatür değeri değildir.
Hepsi kartın 10 g tetik eşiğini aşacak şekilde seçildi (aşmayan olayı kart zaten göndermez).

| Olay | Etiket | Biçim | Parametreler |
|---|---|---|---|
| Darbe | `darbe` | yarım sinüs, üçgen ya da dikdörtgen tek darbe | tepe 15–180 g, süre 4–15 ms, rastgele yön; jiro tepe 100–1500 °/s |
| Titreşim (sensör kutusuna tıklama/vurma) | `darbe_degil` | sönümlü, işaret değiştiren salınım | tepe 20–60 g, sönüm 2–6 ms, 350–700 Hz |
| Sert baş hareketi (eskiv, kafa sallama) | `darbe_degil` | uzun, yumuşak yarım sinüs | tepe 11–16 g, süre 40–120 ms |
| Kaskın yere bırakılması/düşmesi | `darbe_degil` | önce serbest düşme (≈ 0 g), sonra kısa çarpma ve 3 sekme | ilk çarpma tepe 20–90 g, 0,8–2 ms |

Tüm olaylarda: yerçekimi +z yönünde 1 g, sensör gürültüsü X/Y/Z = 0,235 / 0,255 / 0,340 g
(standart sapma; gerçek kartta ölçüldü, aşağıya bak), ADXL375
ölçüm sınırında (±200 g) kırpma ve doyma bayrağı, jiroskop 1 kHz'de yenilenip tutulur
(gerçek karttaki gibi), istenirse paketlerin rastgele bir oranı kaybolur. Rastgele seansta
olayların %20'si darbe değildir (`hareket_orani`). Seviye için kullanılan HIC15 eşikleri
kartla aynıdır (tepe ivme 66 / 106 g).

### Gerçek sensör verisinden farkı

- Darbe biçimleri ideal matematiksel şekillerdir. Gerçek darbede kask köpüğü, kafa–boyun
  hareketi, birden çok tepe ve eksenler arası karmaşık ilişki vardır.
- Gürültünün **büyüklüğü** gerçek karttan ölçüldü, ama biçimi beyaz Gauss gürültüsü kabul
  edildi. Sensörün iç alçak geçiren filtresi (≈ 1600 Hz), sıcaklık kayması, kablo ve
  montaj titreşimi modellenmedi.
- Simülatörde sensör kartın kalibrasyon sabitlerine tam uyar. Gerçek kartta küçük artık
  hata var: durağan kayıtta X/Y ortalaması 0 yerine ≈ −0,07 / −0,08 g çıktı.
- Jiroskop sinyali ivmeden türetilmiyor, ayrı ve basit bir biçimle üretiliyor.
- Darbe olmayan olaylar darbeden **ayrışacak şekilde** tasarlandı (süre, salınım, serbest
  düşme). Gerçek veride sınıflar daha çok örtüşecek; bu yüzden asıl sınama gerçek
  etiketli kayıtlarla yapılacak.
- Paket kayıpları birbirinden bağımsız varsayıldı; gerçek kablosuz kayıplar art arda
  (öbek hâlinde) olabilir.

### Etiketli test kümesi (20 örnek)

Darbe ayrımını sınamak için (başarı ölçütleri: duyarlılık ve yanlış alarm oranı) iki aşamalı
bir yöntem kullanılır.

**1. Sentetik küme (hazır):** `python araclar\etiketli_test_kumesi.py` komutu
`data\ornek\` içine 20 olaylık bir küme yazar: 10 darbe + 10 darbe değil (4 titreşim, 3 baş
hareketi, 3 kask bırakma). Parametreler `src/darbe/test_kumesi.py` içinde elle seçildi;
aralıklara yayılır ve sınır durumlarını içerir: 15 g'lik zayıf darbe, 4 ms'lik sivri darbe,
tek eksende 200 g'yi aşıp kırpılan darbe, 16 g'lik sert baş hareketi. Olaylar programın
normal hattından geçer ve README'deki CSV biçiminde kaydedilir; `etiket` sütunu doludur.
Gerçek parametreler `_tanim.csv` dosyasındadır. Aynı tohum her seferinde aynı dosyayı üretir.

**2. Gerçek küme (sensör gelince):** aşağıdaki *Kayıt protokolü* ile alınır. Darbeler insan
üzerinde değil, kaska takılı bir mankende uygulanır.

**Sınırlama:** 10 + 10 örnek ilk sınama içindir, ölçütü kesin kanıtlamaya yetmez. Örneğin 10
darbenin 10'u doğru bulunsa bile duyarlılığın %95 güven aralığının alt sınırı ≈ %69'dur
(Clopper–Pearson); 10 darbe olmayan olayın hiçbiri alarm vermese bile yanlış alarm oranının
üst sınırı ≈ %31'dir. Hedef değerler belirlenirken gereken örnek sayısı da buna göre seçilmeli.

## Kayıt protokolü (gerçek etiketli kayıt)

Amaç: Sensör kartı gelince darbe ayrımının duyarlılık ve yanlış alarm oranını ölçecek, kartın
sonuçlarını bağımsız hesapla karşılaştıracak ilk **gerçek etiketli** kaydı almak. Kayıt
arkadaşımla (donanım) birlikte yapılır; süre yaklaşık 30–40 dakika.

> **Şu an uygulanamaz.** Kayıt için kartın şunları yapıyor olması gerekir: çerçeveli USB çıkışı,
> DURUM ve HAM paketleri (160 örneklik tetik öncesi tampon dahil), sabit kalibrasyon ve kaskın
> içine sabitlenmiş, pille çalışan bir kart (pertinaks ya da PCB). Durum:
> [docs/donanim_kararlari.md](docs/donanim_kararlari.md) > "Kartın durumu".

### Güvenlik

- **Hiçbir darbe insan başına uygulanmaz.** Kask, sabitlenmiş bir kafa mankenine (boks mankeni
  ya da kafa modeli) takılır; darbeler mankene eldivenli yumrukla ya da darbe pediyle uygulanır.
- Sarkaç testi ve sporcu düşürme yoktur.
- Manken devrilmeyecek şekilde sabitlenir; vuran kişi boks eldiveni takar.
- "Kaskı bırakma" olayında kask boştur ve en çok 30 cm yükseklikten bırakılır.
- Lityum pil her bloktan önce gözle kontrol edilir (şişme, ezilme, ısınma); hasarlı pille kayıt
  yapılmaz, kart kaskın içinde sabit ve yalıtılmış olmalıdır.
- Kayıtta hiçbir insan kaskı takmaz. Baş hareketi (6. blok) de kask mankendeyken, manken
  elle hareket ettirilerek üretilir; böylece insan katılımı ve etik onam gerekmez.

### Başlamadan önce

- [ ] Sensörün kasktaki yeri ve X/Y/Z eksenlerinin yönü fotoğraflanır (`docs/` klasörüne).
- [ ] Kartın kalibrasyon sabitleri ve tetik eşiği arkadaşımdan alınır, seans notuna yazılır.
- [ ] Alıcı kart bilgisayara takılı; uygulamada kaynak olarak COM portu seçili, bağlantı yeşil,
  DURUM paketleri geliyor, "CSV kaydet" işaretli.
- [ ] Sporcu kodu olarak **S90** (düzenek kaydı; S90–S99 düzenek kayıtlarına ayrıldı), seans
  türü "antrenman" seçilir.
- [ ] Telefon kamerası mankeni ve uygulama ekranını birlikte görecek şekilde kayda başlar.

### Olaylar ve tekrar sayısı

Her satır bir **blok**dur. Blok numarası arayüzdeki **Raunt** alanına yazılır; böylece CSV'deki
her olayın hangi bloktan geldiği bellidir. Tekrarlar arasında en az 3 saniye beklenir.

| Blok | Etiket | Olay | Nasıl | Tekrar |
|---|---|---|---|---|
| 1 | darbe | önden düz yumruk | mankenin yüzüne/alnına, eldiven ya da pedle | 10 |
| 2 | darbe | yandan kroşe | 5 sağdan, 5 soldan | 10 |
| 3 | darbe | alttan / üstten | 5 aparkat, 5 üstten | 10 |
| 4 | darbe değil | sensöre tıklama | parmakla kaskın sensör bölgesine | 10 |
| 5 | darbe değil | kaskı bırakma | kask boşken 20–30 cm'den masaya | 10 |
| 6 | darbe değil | sert baş hareketi | kask mankenin başındayken manken elle hızla döndürülür / sallanır (eskiv, kafa sallama benzeri); vuruş yok | 10 |

Darbe bloklarında her 10 tekrarın yaklaşık 4'ü hafif, 3'ü orta, 3'ü sert vurulur; şiddet
öznel olarak blok formuna yazılır. Toplam 30 darbe + 30 darbe değil.

### Etiketleme

1. **Kayıt anında:** Her olay listeye düşünce arayüzdeki **Darbe / Darbe değil** düğmesine
   basılır (blokun etiketi).
2. **Blok formu:** Her blok için elle bir satır doldurulur; özellikle **tetiği gelmeyen**
   darbeler sayılır, çünkü bunlar da kaçırılmış darbedir (duyarlılıkta YN).
3. **Video ile kontrol:** Kayıttan sonra `pc_zamani` ile video eşleştirilir. Beklenmeyen bir
   olay (ör. mankenin sallanıp ikinci kez çarpması) varsa etiket boş bırakılır ve `not`
   sütununa yazılır.

### Dosyalar

| Dosya | İçerik |
|---|---|
| `S90_<tarih>_<saat>_seans.csv`, `_olaylar.csv`, `_ham.csv` | uygulamanın yazdığı kayıt (README > CSV kayıt formatı) |
| `S90_<tarih>_<saat>_bloklar.csv` | elle doldurulan blok formu, sütunlar: `blok;etiket;olay;siddet_hafif;siddet_orta;siddet_sert;planlanan;listede_gorulen;tetik_yok;not` |
| `docs/duzenek_<tarih>.jpg` | sensör yeri ve eksen fotoğrafı |

Kayıt kontrol edildikten sonra `data/kayitlar/`'dan `data/ornek/`'e kopyalanıp depoya eklenir
(düzenek kaydı olduğu için kişisel veri içermez). Değerlendirme:
`python araclar\ayrim_degerlendir.py --kayit data\ornek\S90_..._olaylar.csv`.

### Arkadaşımdan (donanım) beklenenler

- Alıcının **çerçeveli USB çıkışı** (`AA 55` + uzunluk + yük + CRC; bkz. *Arayüz sözleşmesi*)
- ADXL375 **kalibrasyon sabitleri** ve kayıt sırasındaki **tetik eşiği**
- Sensörün kasktaki **montajı ve eksen yönleri**

## Bağımsız doğrulama (MATLAB kapsamdan çıkarıldı)

İlk planda HIC15 ve filtre hesabının MATLAB'da ayrıca yeniden yazılması vardı; bu kısım
**danışman onayıyla projeden çıkarıldı** (Aralık 2026). Hesabın doğruluğu şu yollarla
gösteriliyor:

- **Analitik testler:** Sonucu elle hesaplanabilen dikdörtgen, yarım sinüs ve üçgen darbelerde
  HIC15'in kapalı çözümle karşılaştırılması (`tests/test_hesap.py`).
- **Kartın sonucunun bağımsız yeniden hesabı:** Uygulama, kartın gönderdiği her sonucu ham
  veriden kendi hesaplıyor ve farkı gösteriyor (`src/darbe/hesap.py`).
- **Kartın C kodu ile karşılaştırma:** Donanım ekibinin kart kodu (hesap.h) bilgisayarda
  derlenip yazılım tarafının kart hesabı referansıyla 600 olayda karşılaştırıldı; ÖZET'in 8
  sayısal alanında uyuşmazlık 0 (bkz. docs/donanim_kararlari.md).

İki filtre kesim frekansının (500 Hz ve 1000 Hz) Python'daki karşılaştırması için:
`python araclar\filtre_karsilastirma.py` → `data/ornek/<kayıt>_python_filtre.csv`.

## Klasör yapısı

```
C:\darbe_olcer
├─ README.md            bu dosya: proje, sözleşme, kurulum
├─ requirements.txt     Python paketleri ve sürümleri
├─ pyproject.toml       proje ve test ayarları
├─ calistir.py          masaüstü uygulamasını başlatır
├─ src/darbe/           Python kaynak kodu (protokol, hesap, simülatör, arayüz)
├─ tests/               otomatik testler (pytest)
├─ araclar/             tek seferlik analiz betikleri (ör. örnekleme/kırpılma analizi)
├─ data/ornek/          depoda paylaşılan örnek kayıtlar: 20 olaylık etiketli sentetik küme
│                       (S00_..._olaylar/ham/seans/tanim.csv), örnekleme analizi sonuçları
├─ data/kayitlar/       gerçek seans kayıtları (varsayılan olarak depoya gönderilmez)
└─ docs/                şema, ekran görüntüsü, donanım ekibiyle kararlar, analiz tabloları
```

## Kurulum ve çalıştırma (Windows 11)

```
cd /d C:\darbe_olcer
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m pytest -v
python araclar\analiz_ornekleme.py
python araclar\simulator_dene.py
python araclar\etiketli_test_kumesi.py
python araclar\ayrim_degerlendir.py
python araclar\filtre_karsilastirma.py
python araclar\gurultu_analiz.py <gürültü kaydı.csv> --sure 60
python araclar\gercek_kart_deneme.py --portlar
python araclar\gercek_kart_deneme.py --port COM8 --olay 10 --ad darbe10
python calistir.py
```

`python calistir.py` masaüstü uygulamasını açar. Kaynak olarak **Simülatör** ya da alıcı kartın
COM portu seçilir; kayıtlar `data\kayitlar\` klasörüne yazılır.

Gerçek cihaza geçiş tek ayardır: `python araclar\simulator_dene.py --port COM8`
(takılı portlar: `--portlar`).

## Yapılacaklar

- [x] Ortam kurulumu (Python 3.12, sanal ortam, Git)
- [x] Ortak paket sözleşmesi v1 (ÖZET 29 B, DURUM 12 B, HAM 0x03) + protokol kodu ve testleri
- [x] Bağımsız hesap: HIC15, tepe ivme, yön, Δv, darbe süresi + analitik testler
- [x] Örnekleme hızı ve kırpılma hatasının sayısal analizi (docs/analiz_ornekleme.md)
- [x] Simülatör (gerçek kartla aynı baytlar, darbe olmayan olaylar dahil) + seri port kaynağı
- [x] Arayüz: risk göstergesi, son darbe grafiği, seans özeti, sayaçlar, CSV kaydı, etiketleme
- [x] 20 örneklik etiketli sentetik test kümesi
- [x] Ham verinin filtrelenmesi (ilk sürüm)
- [x] Darbe / darbe değil ayrımı (ilk sürüm) ve etiketli kümede duyarlılık / yanlış alarm ölçümü
- [ ] Ayrımın gerçek etiketli kayıtlarda ölçülmesi ve eşiklerin ayarlanması
- [x] Uyarı gecikmesinin ölçülmesi (uçtan uca 372 ± 32 ms; hedef 200 ms sağlanmadı)
- [x] ~~MATLAB çapraz doğrulama~~ — danışman onayıyla kapsamdan çıkarıldı
- [x] Kayıt protokolü
- [x] Başarı ölçütleri için kaynaklı hedef önerisi (danışmanla kesinleşecek)
- [ ] Donanımdan beklenenler: kalibrasyon sabitleri, eksen yönleri, çerçeveli USB çıkışı
- [x] İlk gerçek veri: donanım ekibinin düşürme denemesinde kart ↔ bağımsız hesap karşılaştırması
- [x] Gerçek durağan gürültü ölçümü; simülatör gürültüsü ölçülen değere güncellendi
- [ ] Darbe ayrımının gerçek veriye göre yeniden ayarlanması (serbest düşme kuralı)
- [x] Gerçek kartla bu uygulama üzerinden ilk canlı kayıt (10 olay, 26/26 parça, CRC 0)
- [x] Ölçüm: uyum, yanlış alarm, iletişim, gecikme (breadboard ile)
- [ ] Gerçek darbe verisinde duyarlılık (kask ve manken düzeneği bekleniyor)
- [ ] Risk eşikleri için kaynaklı literatür taraması (danışmanla karar)
