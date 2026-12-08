"""
gurultu_analiz.py - Hareketsiz gürültü kaydının ortalaması ve standart sapması (Adım 5/7).

Girdi: arkadaşımın 11_ham_gurultu_kaydi koduyla, seri_kaydet.py --sessiz ile alınmış dosya.
Satırlar: '#' ile başlayan bilgi satırları, 'ax,ay,az' başlığı ve ham LSB satırları (ax,ay,az).
Son bilgi satırı:  # BITTI ornek: N, sure_ms: M, ornek/s: F, fifo_tasmasi: T

Hesap: ilk --sure saniyedeki örnekler (örnek sayısı = süre x ölçülen örnek/s). Her eksen için
ortalama ve standart sapma hem LSB hem g olarak; g'ye çevirmede kartın 6 yönlü kalibrasyon
sabitleri (hesap.Kalibrasyon) kullanılır. Bileşke ivme |a| için de ortalama ve standart sapma.

Çalıştırma (C:\\darbe_olcer, .venv açık):
    python araclar\\gurultu_analiz.py data\\gercek_kart\\gurultu_30s_3200hz.csv
Çıktı: aynı klasöre <dosya>_ozet.csv (anahtar;deger, Türkçe Excel).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from darbe.hesap import Kalibrasyon      # noqa: E402
from darbe.kayit import tr               # noqa: E402

BITTI = re.compile(r"#\s*BITTI\s+ornek:\s*(\d+),\s*sure_ms:\s*(\d+),\s*ornek/s:\s*([\d.]+),"
                   r"\s*fifo_tasmasi:\s*(\d+)")
SATIR = re.compile(r"^\s*(-?\d+),(-?\d+),(-?\d+)\s*$")


def oku(yol: Path):
    ornekler, bitti, bozuk = [], None, 0
    basladi = False
    for satir in yol.read_text(encoding="utf-8", errors="replace").splitlines():
        if satir.startswith("#"):
            m = BITTI.search(satir)
            if m:
                bitti = dict(ornek=int(m[1]), sure_ms=int(m[2]), hz=float(m[3]), tasma=int(m[4]))
            continue
        if satir.strip() == "ax,ay,az":
            basladi = True
            continue
        m = SATIR.match(satir)
        if m and basladi:
            ornekler.append((int(m[1]), int(m[2]), int(m[3])))
        elif basladi and satir.strip():
            bozuk += 1
    return np.array(ornekler, dtype=float).reshape(-1, 3), bitti, bozuk


def analiz(ham: np.ndarray, hz: float, sure_s: float, kal: Kalibrasyon = Kalibrasyon()) -> dict:
    n = min(len(ham), int(round(sure_s * hz)))
    x = ham[:n]
    g = (x - np.asarray(kal.ofset_lsb)) / np.asarray(kal.lsb_per_g)
    b = np.linalg.norm(g, axis=1)
    s = {"kullanilan_ornek": n, "kullanilan_sure_s": n / hz, "ornekleme_hz": hz}
    for i, e in enumerate("xyz"):
        s[f"ort_{e}_lsb"] = x[:, i].mean()
        s[f"std_{e}_lsb"] = x[:, i].std(ddof=1)
        s[f"ort_{e}_g"] = g[:, i].mean()
        s[f"std_{e}_g"] = g[:, i].std(ddof=1)
        s[f"tepe_tepe_{e}_g"] = g[:, i].max() - g[:, i].min()
    s["ort_bileske_g"] = b.mean()
    s["std_bileske_g"] = b.std(ddof=1)
    s["maks_bileske_g"] = b.max()
    return s


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("dosya")
    ap.add_argument("--sure", type=float, default=30.0, help="kullanılacak süre, s (varsayılan 30)")
    ap.add_argument("--hz", type=float, default=None,
                    help="örnekleme hızı; verilmezse dosyanın BITTI satırından (yoksa 3190)")
    a = ap.parse_args()
    yol = Path(a.dosya)
    ham, bitti, bozuk = oku(yol)
    if len(ham) == 0:
        sys.exit("Dosyada 'ax,ay,az' başlığından sonra örnek bulunamadı.")
    hz = a.hz or (bitti["hz"] if bitti else 3190.0)
    print(f"Dosya: {yol}  ({len(ham)} örnek, bozuk satır {bozuk})")
    if bitti is None:
        print("UYARI: '# BITTI' satırı yok; kayıt yarıda kesilmiş olabilir, FIFO taşması bilinmiyor.")
    else:
        print(f"Kart: {bitti['ornek']} örnek, {bitti['sure_ms'] / 1000:.1f} s, {bitti['hz']:.1f} örnek/s, "
              f"FIFO taşması {bitti['tasma']}")
        if bitti["tasma"]:
            print("UYARI: FIFO taşması 0 değil, örnek kaçmış. Bu kaydı kullanma, yeniden al.")
        if bitti["ornek"] != len(ham):
            print(f"UYARI: dosyadaki örnek sayısı ({len(ham)}) kartın saydığından "
                  f"({bitti['ornek']}) farklı; bilgisayar satır kaçırmış olabilir.")
    s = analiz(ham, hz, a.sure)
    if s["kullanilan_sure_s"] < a.sure - 0.5:
        print(f"UYARI: kayıt {a.sure:g} s'den kısa; {s['kullanilan_sure_s']:.1f} s kullanıldı.")
    print(f"\nİlk {s['kullanilan_sure_s']:.1f} s ({s['kullanilan_ornek']} örnek):")
    print(f"{'eksen':6} {'ort (LSB)':>10} {'std (LSB)':>10} {'ort (g)':>9} {'std (g)':>9} {'tepe-tepe (g)':>14}")
    for e in "xyz":
        print(f"{e:6} {s[f'ort_{e}_lsb']:>10.2f} {s[f'std_{e}_lsb']:>10.3f} {s[f'ort_{e}_g']:>9.4f} "
              f"{s[f'std_{e}_g']:>9.4f} {s[f'tepe_tepe_{e}_g']:>14.3f}")
    print(f"bileşke ort {s['ort_bileske_g']:.4f} g, std {s['std_bileske_g']:.4f} g, "
          f"en büyük {s['maks_bileske_g']:.3f} g")
    bilgi = {"dosya": yol.name, "dosyadaki_ornek": len(ham), "bozuk_satir": bozuk}
    if bitti:
        bilgi.update(kart_ornek=bitti["ornek"], kart_sure_ms=bitti["sure_ms"],
                     fifo_tasmasi=bitti["tasma"])
    bilgi.update(s)
    cikti = yol.with_name(yol.stem + "_ozet.csv")
    with open(cikti, "w", encoding="utf-8-sig", newline="") as f:
        f.write("anahtar;deger\r\n")
        for k, v in bilgi.items():
            f.write(f"{k};{v if isinstance(v, str) else tr(v, 5)}\r\n")
    print(f"Yazıldı: {cikti}")


if __name__ == "__main__":
    main()
