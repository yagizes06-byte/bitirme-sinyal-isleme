"""
gercek_dusurme_karsilastir.py - Donanım ekibinin GERÇEK düşürme denemelerinde kartın sonucunu bu
yazılımın bağımsız hesabıyla karşılaştırır ve darbe ayrımının gerçek veride nasıl davrandığını yazar.

Veri: donanım ekibinin deposundaki data/hafta6_dusurme klasörü (breadboard, 10 / 20 / 30 cm'den
beşer düşürme, yumuşak yüzey). Her deneme için:
    tum_denemeler.csv       kartın ÖZET sonuçları (ayraç ',', ondalık nokta)
    hXXcm_dYY_ham.csv       aynı olayın 480 ham örneği (ornek_no,ax,ay,az,gx,gy,gz; LSB)
Bu veri bu depoya kopyalanmaz; donanım ekibinin deposundan okunur.

Ne hesaplar:
  - Ham LSB'yi kartın kalibrasyon sabitleriyle g'ye çevirir (hesap.Kalibrasyon varsayılanı).
  - Tepe ivme, HIC15 (dikdörtgen), Δv, darbe süresi: kartın değeriyle fark.
  - Darbe ayrımı: karar, kural ve özellikler; ayrıca tetik öncesi pencerenin İLK 30 ms'sinin
    ortalama ivmesi (serbest düşmenin görünüp görünmediği).

Çalıştırma (C:\\darbe_olcer, .venv açık; arkadaşının deposu C:\\arkadas_deposu'na indirildiyse):
    python araclar\\gercek_dusurme_karsilastir.py C:\\arkadas_deposu\\data\\hafta6_dusurme
Çıktı:
    docs\\gercek_dusurme_karsilastirma.md
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from darbe import hesap                       # noqa: E402
from darbe.ayrim import siniflandir           # noqa: E402
from darbe.filtre import alcak_geciren        # noqa: E402

ILK_MS = 30.0      # serbest düşmeye bakılan, tetik öncesi pencerenin ilk kısmı


def sayi(x: str) -> float:
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def tr(x: float, n: int = 2) -> str:
    return "-" if x != x else f"{x:.{n}f}".replace(".", ",")


def main() -> None:
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    klasor = Path(sys.argv[1])
    ozet = list(csv.DictReader(open(klasor / "tum_denemeler.csv", encoding="utf-8-sig")))
    kal = hesap.Kalibrasyon()
    n_ilk = int(ILK_MS / 1000 * hesap.ORNEKLEME_HZ)
    satirlar, farklar = [], {"tepe": [], "hic": [], "dv": [], "sure": []}

    for r in ozet:
        h, d = int(sayi(r["yukseklik_cm"])), int(r["deneme_no"])
        dosya = klasor / f"h{h}cm_d{d:02d}_ham.csv"
        if not dosya.exists():
            print("ham dosya yok, atlandı:", dosya.name)
            continue
        ham = np.array([[int(v) for v in s[1:7]] for s in csv.reader(open(dosya, encoding="utf-8-sig"))
                        if s and s[0] != "ornek_no"])
        a, _ = hesap.fiziksele_cevir(ham, kal)
        b = hesap.bileske(a)
        py = dict(tepe=float(b.max()), hic=hesap.hic15(b, yontem="dikdortgen").hic,
                  dv=hesap.delta_v(a).delta_v_m_s, sure=hesap.darbe_suresi_s(a) * 1e6)
        kart = dict(tepe=sayi(r["adxl_tepe_g"]), hic=sayi(r["hic15"]), dv=sayi(r["delta_v_m_s"]),
                    sure=sayi(r["darbe_suresi_us"]))
        for k in farklar:
            farklar[k].append(abs(kart[k] - py[k]))
        ay = siniflandir(a)
        ilk = float(np.linalg.norm(alcak_geciren(a)[:n_ilk].mean(axis=0)))
        satirlar.append((h, d, kart, py, ay, ilk))
        print(f"{h:2d} cm d{d}: kart tepe {kart['tepe']:7.2f} / py {py['tepe']:7.2f} g | "
              f"HIC15 {kart['hic']:6.1f} / {py['hic']:7.2f} | ayrım: {ay.kural}")

    L = ["# Gerçek düşürme denemesi: kart ↔ bağımsız hesap ve darbe ayrımı", "",
         "`araclar/gercek_dusurme_karsilastir.py` tarafından üretildi; elle düzenlemeyin.", "",
         f"Veri: donanım ekibinin `{klasor.name}` kaydı ({len(satirlar)} düşürme, breadboard, yumuşak "
         "yüzey). Kalibrasyon: kartın 6 yönlü sabitleri (iki tarafta aynı).", "",
         "## Kart ile bağımsız hesap arasındaki en büyük mutlak fark", "",
         "| Büyüklük | En büyük fark | Paketteki çözünürlük |", "|---|---|---|",
         f"| Tepe ivme | {tr(max(farklar['tepe']), 4)} g | 0,01 g |",
         f"| HIC15 | {tr(max(farklar['hic']), 3)} | 0,1 |",
         f"| Δv | {tr(max(farklar['dv']), 4)} m/s | 0,001 m/s |",
         f"| Darbe süresi | {tr(max(farklar['sure']), 1)} µs | 1 µs |", "",
         "## Olay olay", "",
         "| h (cm) | Deneme | Kart tepe (g) | Py tepe (g) | Kart HIC15 | Py HIC15 | Kart Δv (m/s) | Py Δv (m/s) "
         "| Ayrım kararı (kural) | Tetik öncesi ort. (g) | İlk 30 ms ort. (g) | Tepe genişliği (ms) | Yön tutarlılığı |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for h, d, k, p, ay, ilk in satirlar:
        o = ay.ozellikler
        L.append(f"| {h} | {d} | {tr(k['tepe'])} | {tr(p['tepe'])} | {tr(k['hic'], 1)} | {tr(p['hic'])} | "
                 f"{tr(k['dv'], 3)} | {tr(p['dv'], 3)} | {'darbe' if ay.darbe_mi else 'darbe değil'} "
                 f"({ay.kural}) | {tr(o.a_ref_g)} | {tr(ilk)} | {tr(o.genislik_ms)} | {tr(o.yon_tutarliligi)} |")
    L.append("")
    (KOK / "docs" / "gercek_dusurme_karsilastirma.md").write_text("\n".join(L), encoding="utf-8")
    print("\nEn büyük farklar: tepe %.4f g, HIC15 %.3f, Δv %.4f m/s, süre %.1f µs" %
          tuple(max(farklar[k]) for k in ("tepe", "hic", "dv", "sure")))
    print("Yazıldı: docs/gercek_dusurme_karsilastirma.md")


if __name__ == "__main__":
    main()
