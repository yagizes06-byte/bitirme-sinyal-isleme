"""
olcum_ozet.py - Adım 6: bütün ölçümleri tek yerde toplar, ortalama / standart sapma / oranları hesaplar
ve hedeflerle karşılaştırır. Sonuç: ekrana ve docs\\olcum_sonuclari.md dosyasına.

Okunan dosyalar (bulunmayan atlanır ve ekranda belirtilir):
  Kalem tıklamaları (protokolde "darbe değil", blok 4 ve 7):
    data\\gercek_kart\\darbe10_olaylar.csv, data\\olcum\\blok4_kalem2_olaylar.csv,
    data\\olcum\\blok7_gecikme_olaylar.csv (arayüz kaydı)
  İletişim sayaçları: data\\gercek_kart\\darbe10_sayaclar.csv, data\\olcum\\*_sayaclar.csv
  Gecikme: data\\olcum\\gecikme_sonuc.csv (önce araclar\\gecikme_hesapla.py çalıştırılır)
  Gürültü: data\\gercek_kart\\gurultu_60s_3200hz_mpu_acik_ozet.csv
  Sentetik etiketli küme: data\\ornek\\S00_20261116_120000_olaylar.csv

Güven aralıkları: Clopper–Pearson, %95 (iki yönlü).

Çalıştırma (C:\\darbe_olcer, .venv açık):
    python araclar\\gecikme_hesapla.py
    python araclar\\olcum_ozet.py
"""

from __future__ import annotations

import statistics
import sys
from pathlib import Path

from scipy.stats import beta

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from darbe.degerlendirme import kaydi_degerlendir     # noqa: E402
from darbe.kayit import csv_oku, sayi                 # noqa: E402

KOK = Path(__file__).resolve().parents[1]
KALEM = [("Canlı test", "data/gercek_kart/darbe10_olaylar.csv"),
         ("Blok 4", "data/olcum/blok4_kalem2_olaylar.csv"),
         ("Blok 7", "data/olcum/blok7_gecikme_olaylar.csv")]
SAYAC = [("Canlı test", "data/gercek_kart/darbe10_sayaclar.csv"),
         ("Blok 4", "data/olcum/blok4_kalem2_sayaclar.csv"),
         ("İletişim 1 m", "data/olcum/iletisim_1m_sayaclar.csv"),
         ("İletişim 5 m", "data/olcum/iletisim_uzak_sayaclar.csv")]
GECIKME = "data/olcum/gecikme_sonuc.csv"
GURULTU = "data/gercek_kart/gurultu_60s_3200hz_mpu_acik_ozet.csv"
SENTETIK = "data/ornek/S00_20261116_120000_olaylar.csv"


def sayac_oku(p: Path) -> dict:
    """anahtar;deger dosyası; sayıya çevrilemeyen değerler (kaynak adı, tarih) atlanır."""
    d = {}
    for r in csv_oku(p):
        try:
            d[r["anahtar"]] = sayi(r["deger"])
        except ValueError:
            pass
    return d


def cp(k: int, n: int) -> tuple[float, float]:
    """Clopper–Pearson %95 aralığı (oran olarak)."""
    alt = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1)
    ust = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
    return alt, ust


def yuzde(x: float) -> str:
    return f"%{x * 100:.1f}".replace(".", ",")


def ozet(v: list[float], n: int = 4) -> str:
    if not v:
        return "-"
    s = statistics.stdev(v) if len(v) > 1 else 0.0
    return f"ort {v and statistics.mean(v):.{n}f} ± {s:.{n}f} (std), en çok {max(v):.{n}f}"


def main() -> None:
    satirlar: list[str] = []

    def yaz(m: str = "") -> None:
        print(m)
        satirlar.append(m)

    # --- kalem tıklamaları -------------------------------------------------------------
    olaylar, eksik_dosya = [], []
    for ad, yol in KALEM:
        p = KOK / yol
        if not p.exists():
            eksik_dosya.append(yol)
            continue
        for r in csv_oku(p):
            if r.get("olay_no"):
                r["_kaynak"] = ad
                olaylar.append(r)
    tamam = [r for r in olaylar if r["durum"] == "tamam"]
    farklar = {"tepe_g": [], "hic15": [], "dv_m_s": [], "sure_us": []}
    for r in tamam:
        farklar["tepe_g"].append(abs(sayi(r["kart_tepe_g"]) - sayi(r["py_tepe_g"])))
        farklar["hic15"].append(abs(sayi(r["kart_hic15"]) - sayi(r["py_hic15"])))
        farklar["dv_m_s"].append(abs(sayi(r["kart_delta_v_m_s"]) - sayi(r["py_delta_v_m_s"])))
        farklar["sure_us"].append(abs(sayi(r["kart_darbe_suresi_ms"]) -
                                      sayi(r["py_darbe_suresi_ms"])) * 1000)
    yp_yazilim = sum(1 for r in tamam if r.get("py_darbe_mi") == "1")
    yp_kart = sum(1 for r in tamam if (sayi(r["kart_seviye"]) or 0) >= 1)
    n = len(tamam)

    yaz("# Ölçüm sonuçları (Adım 6)")
    yaz()
    if eksik_dosya:
        yaz(f"Bulunamayan dosyalar: {', '.join(eksik_dosya)}")
        yaz()
    yaz(f"## 1. Kart ↔ bağımsız hesap uyumu ({n} gerçek olay, kalem tıklaması)")
    yaz()
    yaz("| Büyüklük | Mutlak fark: ortalama ± std | En büyük | Hedef (paket çözünürlüğünün yarısı) |")
    yaz("|---|---|---|---|")
    for ad, k, hedef, b in (("Tepe ivme (g)", "tepe_g", 0.005, 4), ("HIC15", "hic15", 0.05, 3),
                             ("Δv (m/s)", "dv_m_s", 0.0005, 4), ("Darbe süresi (µs)", "sure_us", 0.5, 2)):
        v = farklar[k]
        if v:
            s = statistics.stdev(v) if len(v) > 1 else 0.0
            durum = "sağlandı" if max(v) <= hedef + 1e-9 else "sağlanmadı"
            yaz(f"| {ad} | {statistics.mean(v):.{b}f} ± {s:.{b}f} | {max(v):.{b}f} | ≤ {hedef:g}: {durum} |"
                .replace(".", ","))
    yaz("Not: arayüzün kaydı (Blok 7) değerleri 3 ondalıkla yazar; o olaylarda farklar bu yuvarlamayı da içerir.")
    yaz()

    yaz(f"## 2. Yanlış alarm / özgüllük ({n} kalem tıklaması, hepsi \"darbe değil\")")
    yaz()
    if n:
        a1, u1 = cp(yp_yazilim, n)
        a2, u2 = cp(yp_kart, n)
        yaz("| Karar | Yanlış alarm | Oran (%95 GA) | Özgüllük |")
        yaz("|---|---|---|---|")
        yaz(f"| Yazılımın ayrımı | {yp_yazilim}/{n} | {yuzde(yp_yazilim / n)} ({yuzde(a1)}–{yuzde(u1)}) "
            f"| {yuzde(1 - yp_yazilim / n)} |")
        yaz(f"| Yalnız kartın seviyesi (Sarı/Kırmızı = alarm) | {yp_kart}/{n} | {yuzde(yp_kart / n)} "
            f"({yuzde(a2)}–{yuzde(u2)}) | {yuzde(1 - yp_kart / n)} |")
        yaz("Hedef: % ___ (kaynak yok)")
        kurallar = {}
        for r in tamam:
            kurallar[r.get("py_ayrim_kurali", "")] = kurallar.get(r.get("py_ayrim_kurali", ""), 0) + 1
        yaz("Ayrım kuralları: " + ", ".join(f"{k}: {v}" for k, v in sorted(kurallar.items())))
    yaz()

    yaz("## 3. Darbe tespit duyarlılığı")
    yaz()
    yaz("Gerçek \"darbe\" sınıfından olay yok (kask/manken düzeneği hazır değil): ___")
    p = KOK / SENTETIK
    if p.exists():
        k = kaydi_degerlendir(p).karisiklik
        dogruluk = (k.dp + k.dn) / (k.dp + k.dn + k.yp + k.yn)
        ozg = k.dn / (k.dn + k.yp) if k.dn + k.yp else float("nan")
        kes = k.dp / (k.dp + k.yp) if k.dp + k.yp else float("nan")
        f1 = 2 * kes * k.duyarlilik / (kes + k.duyarlilik) if kes + k.duyarlilik else float("nan")
        a, u = cp(k.dp, k.dp + k.yn)
        yaz(f"Sentetik etiketli küme ({k.dp + k.yn} darbe + {k.dn + k.yp} darbe değil): "
            f"DP {k.dp}, YN {k.yn}, YP {k.yp}, DN {k.dn}")
        yaz(f"duyarlılık {yuzde(k.duyarlilik)} (%95 GA {yuzde(a)}–{yuzde(u)}), özgüllük {yuzde(ozg)}, "
            f"doğruluk {yuzde(dogruluk)}, F1 {f1:.2f}".replace(".", ","))
        yaz("Hedef: duyarlılık ≥ %69 ve 30 darbede alt sınır > %69")
    yaz()

    yaz("## 4. İletişim güvenilirliği")
    yaz()
    yaz("| Kayıt | Çerçeve | CRC hatası | Kayıp sira_no | Olay tamam / eksik |")
    yaz("|---|---|---|---|---|")
    top = dict(c=0, crc=0, kayip=0, tamam=0, eksik=0)
    for ad, yol in SAYAC:
        p = KOK / yol
        if not p.exists():
            yaz(f"| {ad} | dosya yok | | | |")
            continue
        s = sayac_oku(p)
        v = dict(c=int(s["cerceve_gecerli"]), crc=int(s["crc_hatasi"]), kayip=int(s["kayip_sira_no"]),
                 tamam=int(s["tamam_olay"]), eksik=int(s["eksik_olay"]))
        for x in top:
            top[x] += v[x]
        yaz(f"| {ad} | {v['c']} | {v['crc']} | {v['kayip']} | {v['tamam']} / {v['eksik']} |")
    yaz(f"| **Toplam** | {top['c']} | {top['crc']} | {top['kayip']} | {top['tamam']} / {top['eksik']} |")
    if top["c"]:
        _, u = cp(top["kayip"], top["c"] + top["kayip"])
        yaz(f"Paket kaybı {top['kayip']}/{top['c'] + top['kayip']}; %95 GA üst sınırı {yuzde(u)}. "
            "Hedef: % ___")
    yaz()

    yaz("## 5. Uyarı gecikmesi")
    yaz()
    p = KOK / GECIKME
    if p.exists():
        g = [sayi(r["saat_gecikme_ms"]) for r in csv_oku(p)]
        v = [sayi(r["video_gecikme_ms"]) for r in csv_oku(p) if r["video_gecikme_ms"]]
        yaz(f"Uçtan uca (kart ve bilgisayar saatleri, {len(g)} vuruş): ortalama {statistics.mean(g):.0f} ± "
            f"{statistics.stdev(g):.0f} ms (std), ortanca {statistics.median(g):.0f}, "
            f"en az {min(g):.0f}, en çok {max(g):.0f} ms")
        if v:
            yaz(f"Uçtan uca (doğrudan video, {len(v)} vuruş): ortanca {statistics.median(v):.0f} ms, "
                f"en az {min(v):.0f}, en çok {max(v):.0f} ms")
        yaz("Hedef (ekip): uçtan uca ≤ 200 ms → " + ("sağlandı" if max(g) <= 200 else "sağlanmadı"))
    else:
        yaz(f"{GECIKME} yok: önce araclar\\gecikme_hesapla.py çalıştırılmalı.")
    yz = [sayi(r["yazilim_gecikme_ms"]) for r in tamam if r.get("yazilim_gecikme_ms")]
    if yz:
        yaz(f"Yazılımın payı (son paketin okunmasından sonucun yazılmasına, {len(yz)} olay): "
            f"ortalama {statistics.mean(yz):.1f} ± {statistics.stdev(yz):.1f} ms, en çok {max(yz):.1f} ms. "
            "Hedef: ___")
    yaz()

    yaz("## 6. Durağan gürültü")
    yaz()
    p = KOK / GURULTU
    if p.exists():
        s = sayac_oku(p)
        yaz(f"std X/Y/Z = {s['std_x_g']:.4f} / {s['std_y_g']:.4f} / {s['std_z_g']:.4f} g; "
            f"bileşke en büyük {s['maks_bileske_g']:.3f} g (tetik eşiği 10 g)")

    cikti = KOK / "docs" / "olcum_sonuclari.md"
    cikti.write_text("\n".join(satirlar) + "\n", encoding="utf-8")
    print(f"\nYazıldı: {cikti}")


if __name__ == "__main__":
    main()
