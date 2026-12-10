"""
gecikme_hesapla.py - Uçtan uca uyarı gecikmesi (vuruş -> olayın bilgisayarda işlenmesi), Blok 7.

Girdiler (data\\olcum\\):
    gecikme.csv                  her vuruş için videodaki iki an (s): kalemin breadboard'a vurduğu an
                                 (ses kaydındaki tıkın başlangıcı) ve olayın ekrandaki tabloya geldiği
                                 ilk kare. video_yavaslatma: o bölümde videonun kaç kat yavaş olduğu
                                 (telefonun ağır çekimi: ilk bölüm 4 kat, son bölüm normal hız).
    blok7_gecikme_olaylar.csv    arayüzün kaydı: pc_zamani (ms) ve kart_zaman_us (kartın tetik anı)

İki yöntem:
  1) Doğrudan video: yalnız normal hızdaki vuruşlar; gecikme = ekran - vuruş (kare süresi ≈ 33 ms).
  2) Saatler: her olay için D = pc_zamani - kart_zaman_us. Kartın ve bilgisayarın saatleri arasındaki
     sabit fark bilinmediği için D'nin mutlak değeri anlamsızdır, ama olaydan olaya değişimi gerçek
     gecikme değişimidir. Sabit fark, 1. yöntemin vuruşlarıyla hizalanır; böylece 11 olayın hepsi için
     gecikme bulunur. (Ağır çekim bölümündeki video süreleri kullanılmaz: o bölümde ses ve görüntü
     arasında kayma görüldü.)
Ayrıca ağır çekim oranı denetlenir: ardışık olaylar arasında video süresi / gerçek süre.

Çalıştırma (C:\\darbe_olcer, .venv açık):
    python araclar\\gecikme_hesapla.py
"""

from __future__ import annotations

import statistics
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from darbe.kayit import csv_oku, sayi       # noqa: E402

KOK = Path(__file__).resolve().parents[1]


def pc_saniye(metin: str) -> float:
    """'2026-12-10 14:15:46,651' -> günün saniyesi."""
    t = datetime.strptime(metin.replace(",", "."), "%Y-%m-%d %H:%M:%S.%f")
    return t.hour * 3600 + t.minute * 60 + t.second + t.microsecond / 1e6


def main() -> None:
    klasor = KOK / "data" / "olcum"
    video = {int(r["olay_no"]): r for r in csv_oku(klasor / "gecikme.csv")}
    kayit = {int(r["olay_no"]): r for r in csv_oku(klasor / "blok7_gecikme_olaylar.csv")
             if r.get("olay_no")}
    olaylar = sorted(set(video) & set(kayit))
    if not olaylar:
        sys.exit("Ortak olay bulunamadı (gecikme.csv ve blok7_gecikme_olaylar.csv).")

    A = [sayi(video[o]["video_vurus_s"]) for o in olaylar]
    S = [sayi(video[o]["video_ekran_s"]) for o in olaylar]
    hiz = [sayi(video[o]["video_yavaslatma"]) for o in olaylar]
    P = [pc_saniye(kayit[o]["pc_zamani"]) for o in olaylar]
    K = [sayi(kayit[o]["kart_zaman_us"]) / 1e6 for o in olaylar]

    print("Ağır çekim denetimi (ardışık olaylar arasında video süresi / gerçek süre):")
    for i in range(1, len(olaylar)):
        print(f"  {olaylar[i - 1]}->{olaylar[i]}: ekran {(S[i] - S[i - 1]) / (P[i] - P[i - 1]):.2f}, "
              f"vuruş {(A[i] - A[i - 1]) / (K[i] - K[i - 1]):.2f}")

    dogrudan = {o: (S[i] - A[i]) * 1000 for i, o in enumerate(olaylar) if hiz[i] == 1}
    if not dogrudan:
        sys.exit("Normal hızda vuruş yok; 1. yöntem yapılamaz.")
    D = {o: (P[i] - K[i]) * 1000 for i, o in enumerate(olaylar)}
    sabit = statistics.mean(D[o] - dogrudan[o] for o in dogrudan)
    saat = {o: D[o] - sabit for o in olaylar}

    print(f"\n{'olay':>5} {'1) video (ms)':>14} {'2) saatler (ms)':>16}")
    for o in olaylar:
        v = f"{dogrudan[o]:.0f}" if o in dogrudan else "-"
        print(f"{o:>5} {v:>14} {saat[o]:>16.0f}")
    d = list(dogrudan.values())
    s = list(saat.values())
    print(f"\n1) Doğrudan video ({len(d)} vuruş): ortanca {statistics.median(d):.0f} ms, "
          f"en az {min(d):.0f}, en çok {max(d):.0f} ms (kare süresi ≈ 33 ms)")
    print(f"2) Saatlerle ({len(s)} vuruş): ortanca {statistics.median(s):.0f} ms, "
          f"en az {min(s):.0f}, en çok {max(s):.0f} ms")
    print("Hedef (ekip): uçtan uca en çok 200 ms")

    cikti = klasor / "gecikme_sonuc.csv"
    with open(cikti, "w", encoding="utf-8-sig", newline="") as f:
        f.write("olay_no;video_gecikme_ms;saat_gecikme_ms\r\n")
        for o in olaylar:
            v = f"{dogrudan[o]:.0f}" if o in dogrudan else ""
            f.write(f"{o};{v};{saat[o]:.0f}\r\n")
    print(f"Yazıldı: {cikti}")


if __name__ == "__main__":
    main()
