"""
gercek_kart_deneme.py - Gerçek kartla ilk uçtan uca deneme (Aşama 7, Adım 5/7).

Alıcı kartın (10_cerceveli_alici) USB çerçevelerini okur. N olay gelince kendisi durur. Her olay
için şunları yazar:
    - gelen HAM parça sayısı / 26 ve eksik parçalar,
    - CRC hatası: önceki olay kapandığından bu olay kapanana kadar görülen ve toplam,
    - kartın hesabı ile bilgisayarın bağımsız hesabı (tepe, HIC15, Δv, süre) ve farkları.
Gelen baytların HİÇBİRİ atılmaz: aynen *_usb_akisi.bin dosyasına yazılır. Böylece sonradan
--dosya ile aynı deneme bilgisayarda yeniden işlenebilir.

Çalıştırma (C:\\darbe_olcer, .venv açık):
    python araclar\\gercek_kart_deneme.py --portlar
        takılı seri portları listeler (alıcıyı takmadan ve taktıktan sonra bak; yeni çıkan COM senin)
    python araclar\\gercek_kart_deneme.py --port COM8 --olay 5 --ad darbe5
        gerçek alıcıdan 5 olay kaydeder
    python araclar\\gercek_kart_deneme.py --port sim --olay 5 --ad prova
        aynı işi simülatörle yapar (donanım gelmeden prova)
    python araclar\\gercek_kart_deneme.py --dosya data\\gercek_kart\\darbe5_usb_akisi.bin --ad darbe5_tekrar
        kaydedilmiş baytları yeniden işler

Dosyalar (--klasor, varsayılan data\\gercek_kart):
    <ad>_usb_akisi.bin   alıcıdan gelen ham baytlar (yalnız --port ile)
    <ad>_olaylar.csv     olay başına bir satır (Türkçe Excel: ';' ve ondalık virgül)
    <ad>_ham.csv         tamam olayların 480 örneği
    <ad>_sayaclar.csv    çerçeve/paket sayaçları ve en büyük farklar
"""

from __future__ import annotations

import argparse
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from darbe.hesap import ON_TETIK_ORNEK, ORNEKLEME_HZ, Kalibrasyon        # noqa: E402
from darbe.isleme import olayi_degerlendir                               # noqa: E402
from darbe.kayit import HAM_SUTUNLARI, OLAY_SUTUNLARI, olay_satiri, tr    # noqa: E402
from darbe.protokol import CerceveAyristirici, Olay, OlayBirlestirici    # noqa: E402

EK_SUTUNLAR = ["alinan_parca", "parca_toplam", "eksik_parcalar", "crc_hatasi_bu_olayda",
               "crc_hatasi_toplam", "fark_tepe_g", "fark_hic15", "fark_delta_v_m_s",
               "fark_sure_us", "yazilim_gecikme_ms"]
SUTUNLAR = OLAY_SUTUNLARI[:4] + EK_SUTUNLAR + OLAY_SUTUNLARI[4:]
RENK = {0: "Yeşil", 1: "Sarı", 2: "Kırmızı"}


def yaz(yol: Path, satirlar: list[list], kip: str = "w", basamak: int = 4) -> None:
    with open(yol, kip, encoding="utf-8-sig" if kip == "w" else "utf-8", newline="") as f:
        for s in satirlar:
            f.write(";".join(h if isinstance(h, str) else tr(h, basamak) for h in s) + "\r\n")


class Deneme:
    """Baytları alır, olayları kapatır, dosyalara yazar. Kaynaktan bağımsızdır."""

    def __init__(self, klasor: Path, ad: str, kal: Kalibrasyon = Kalibrasyon(),
                 blok: int = 0, etiket: str = ""):
        self.kal, self.blok, self.etiket = kal, blok, etiket
        self.ayr = CerceveAyristirici()
        self.bir = OlayBirlestirici(zaman_asimi_s=1.0)
        self.olaylar_yolu = klasor / f"{ad}_olaylar.csv"
        self.ham_yolu = klasor / f"{ad}_ham.csv"
        self.sayac_yolu = klasor / f"{ad}_sayaclar.csv"
        self.satirlar: list[dict] = []
        self.kapanan = 0
        self._crc_onceki = 0
        self.ilk_durum = None
        self.ilk_bayt_s: float | None = None
        yaz(self.ham_yolu, [HAM_SUTUNLARI])
        yaz(self.olaylar_yolu, [SUTUNLAR])

    def besle(self, veri: bytes, simdi_s: float) -> list[dict]:
        """veri: porttan az önce okunan baytlar. Bir olayın son paketi bu baytlardaysa
        yazilim_gecikme_ms = okumadan sonucun hesaplanıp dosyaya yazılmasına kadar geçen süre."""
        t_oku = time.perf_counter()
        if veri and self.ilk_bayt_s is None:
            self.ilk_bayt_s = simdi_s
        biten: list[Olay] = []
        for p in self.ayr.besle(veri):
            biten += self.bir.ekle(p, simdi_s)
            if self.ilk_durum is None and self.bir.son_durum is not None:
                self.ilk_durum = self.bir.son_durum
        tamam = list(biten)
        biten += self.bir.zaman_asimi_kontrol(simdi_s)
        return [self._kapat(o, t_oku if o in tamam else None) for o in biten]

    def _kapat(self, olay: Olay, t_oku: float | None = None) -> dict:
        s = olayi_degerlendir(olay, self.kal)
        d = olay_satiri(s, datetime.now(), self.blok)
        d["etiket"] = self.etiket
        toplam = olay.parca_toplam
        crc = self.ayr.sayac.crc_hatasi
        d.update(alinan_parca=len(olay.parcalar), parca_toplam=toplam,
                 eksik_parcalar=" ".join(map(str, olay.eksik_parcalar)) if toplam else "hepsi",
                 crc_hatasi_bu_olayda=crc - self._crc_onceki, crc_hatasi_toplam=crc)
        self._crc_onceki = crc
        o, p = s.ozet, s.py
        if o is not None and p is not None:
            d.update(fark_tepe_g=abs(o.tepe_ivme_g - p.tepe_g), fark_hic15=abs(o.hic15 - p.hic15),
                     fark_delta_v_m_s=abs(o.delta_v_mm_s / 1000.0 - p.delta_v_m_s),
                     fark_sure_us=abs(o.darbe_suresi_us - p.darbe_suresi_ms * 1000.0))
        if s.durum == "tamam":
            ham = []
            for i in range(len(s.ham)):
                ham.append([s.olay_no, i, round((i - ON_TETIK_ORNEK) / ORNEKLEME_HZ * 1000.0, 4)] +
                           [int(v) for v in s.ham[i]] +
                           [round(float(v), 4) for v in s.a_g[i]] +
                           [round(float(v), 2) for v in s.w_dps[i]])
            yaz(self.ham_yolu, ham, "a")
        if t_oku is not None:
            d["yazilim_gecikme_ms"] = (time.perf_counter() - t_oku) * 1000.0
        self.satirlar.append(d)
        self.kapanan += 1
        yaz(self.olaylar_yolu, [[d.get(k) if d.get(k) is not None else "" for k in SUTUNLAR]], "a")
        return d

    def en_buyuk_farklar(self) -> dict:
        def maks(k):
            v = [d[k] for d in self.satirlar if d.get(k) is not None]
            return max(v) if v else None
        return {k: maks(k) for k in ("fark_tepe_g", "fark_hic15", "fark_delta_v_m_s", "fark_sure_us",
                                     "yazilim_gecikme_ms")}

    def sayaclari_yaz(self, ek: dict) -> dict:
        c, b = self.ayr.sayac, self.bir.sayac
        bilgi = {"cerceve_gecerli": c.gecerli, "crc_hatasi": c.crc_hatasi,
                 "atlanan_bayt": c.atlanan_bayt, "cozum_hatasi": c.cozum_hatasi,
                 "ozet_paketi": b.ozet, "durum_paketi": b.durum, "ham_parca": b.ham_parca,
                 "kayip_sira_no": b.kayip_sira_no, "gec_kopya": b.gec_kopya,
                 "tamam_olay": b.tamam_olay, "eksik_olay": b.eksik_olay}
        bilgi.update({f"en_buyuk_{k}": v for k, v in self.en_buyuk_farklar().items()})
        bilgi.update(ek)
        yaz(self.sayac_yolu, [["anahtar", "deger"]] +
            [[k, "" if v is None else v] for k, v in bilgi.items()], basamak=6)
        return bilgi


def satir_yazdir(d: dict) -> None:
    def f(k, n=2):
        v = d.get(k)
        return "-" if v is None or v == "" else f"{v:.{n}f}"
    seviye = RENK.get(d.get("kart_seviye"), "-")
    ayrim = d.get("py_ayrim_kurali") or "-"
    print(f"{d['olay_no']:>5} {d['durum']:6} {d['alinan_parca']:>3}/{d['parca_toplam'] or '?':<3}"
          f"{d['crc_hatasi_bu_olayda']:>4} {seviye:8} {f('kart_tepe_g'):>8} {f('py_tepe_g'):>8}"
          f" {f('kart_hic15'):>8} {f('py_hic15'):>8} {f('kart_delta_v_m_s', 3):>7}"
          f" {f('py_delta_v_m_s', 3):>7} {ayrim}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", help="COM8 gibi alıcı portu ya da 'sim'")
    ap.add_argument("--dosya", help="kaydedilmiş *_usb_akisi.bin dosyasını yeniden işle")
    ap.add_argument("--portlar", action="store_true", help="takılı seri portları listele")
    ap.add_argument("--olay", type=int, default=5,
                    help="bu kadar olay gelince dur (varsayılan 5; 0 = sınırsız, Ctrl+C ile bitir)")
    ap.add_argument("--blok", type=int, default=0, help="ölçüm bloğu numarası (raunt sütununa)")
    ap.add_argument("--etiket", default="", choices=("", "darbe", "darbe_degil"),
                    help="bu bloktaki planlı olayların etiketi")
    ap.add_argument("--sure", type=float, default=600.0, help="en fazla bekleme, s (varsayılan 600)")
    ap.add_argument("--ad", default="darbe5", help="dosya adlarının başı")
    ap.add_argument("--klasor", default=str(Path("data") / "gercek_kart"))
    a = ap.parse_args()

    if a.portlar:
        from darbe.kaynak import portlari_listele
        portlar = portlari_listele()
        if not portlar:
            print("Seri port bulunamadı. Kablo veri kablosu mu? Kart takılı mı?")
        for port, ack in portlar:
            print(f"{port:8} | {ack}")
        return
    if not (a.port or a.dosya):
        ap.error("--port, --dosya ya da --portlar verilmeli")

    klasor = Path(a.klasor)
    klasor.mkdir(parents=True, exist_ok=True)
    deneme = Deneme(klasor, a.ad, blok=a.blok, etiket=a.etiket)
    baslik = (f"{'olay':>5} {'durum':6} {'parça':>7}{'CRC':>4} {'seviye':8} {'kart tepe':>8} "
              f"{'py tepe':>8} {'kart HIC':>8} {'py HIC':>8} {'kart Δv':>7} {'py Δv':>7} ayrım")
    baslangic = datetime.now()

    if a.dosya:
        veri = Path(a.dosya).read_bytes()
        print(f"Dosya: {a.dosya} ({len(veri)} bayt)\n{baslik}")
        t = 0.0
        for i in range(0, len(veri), 256):            # gerçek akış gibi parça parça
            for d in deneme.besle(veri[i:i + 256], t):
                satir_yazdir(d)
            t += 0.01
        for d in deneme.besle(b"", t + 5.0):
            satir_yazdir(d)
        kaynak_adi = f"dosya {a.dosya}"
    else:
        from darbe.kaynak import kaynak_olustur
        sim = a.port.lower() == "sim"
        if sim:
            kaynak = kaynak_olustur("sim", tohum=7, ortalama_aralik_s=1.5, hareket_orani=0.0)
            akis = None
        else:
            kaynak = kaynak_olustur(a.port)
            akis = open(klasor / f"{a.ad}_usb_akisi.bin", "wb")
        kaynak_adi = kaynak.ad
        hedef = f"{a.olay} olay bekleniyor" if a.olay else "olay sınırı yok"
        print(f"Kaynak: {kaynak.ad}. {hedef} (en fazla {a.sure:g} s). Durdurmak için Ctrl+C.")
        t0 = time.monotonic()
        t = 0.0
        durum_yazildi = uyari_yazildi = False
        try:
            while t <= a.sure and (a.olay == 0 or deneme.kapanan < a.olay):
                veri = kaynak.oku(t)
                if akis and veri:
                    akis.write(veri)
                    akis.flush()
                for d in deneme.besle(veri, t):
                    satir_yazdir(d)
                if not durum_yazildi and deneme.ilk_durum is not None:
                    dr = deneme.ilk_durum
                    print(f"Bağlantı tamam: ilk DURUM paketi geldi (cihaz {dr.cihaz_id}, "
                          f"pil {dr.pil_mv} mV, protokol sürümü {dr.surum}). Şimdi darbeleri yap.")
                    print(baslik)
                    durum_yazildi = True
                if not durum_yazildi and not uyari_yazildi and t > 5.0:
                    print("UYARI: 5 s'dir DURUM paketi yok. Port doğru mu? Alıcıda "
                          "10_cerceveli_alici, vericide 09_darbe_verici yüklü ve açık mı? "
                          "Arduino seri monitörü kapalı mı?")
                    uyari_yazildi = True
                if sim:
                    t += 0.05
                else:
                    time.sleep(0.02)
                    t = time.monotonic() - t0
        except KeyboardInterrupt:
            print("\nDurduruldu.")
        for d in deneme.besle(b"", t + 5.0):              # yarım kalan olayları kapat
            satir_yazdir(d)
        kaynak.kapat()
        if akis:
            akis.close()

    bilgi = deneme.sayaclari_yaz({"veri_kaynagi": kaynak_adi,
                                  "baslangic": baslangic.strftime("%Y-%m-%d %H:%M:%S")})
    print(f"\nÇerçeve: geçerli {bilgi['cerceve_gecerli']}, CRC hatası {bilgi['crc_hatasi']}, "
          f"atlanan bayt {bilgi['atlanan_bayt']}, çözüm hatası {bilgi['cozum_hatasi']}")
    print(f"Paket: ÖZET {bilgi['ozet_paketi']}, DURUM {bilgi['durum_paketi']}, "
          f"HAM {bilgi['ham_parca']}, kayıp sira_no {bilgi['kayip_sira_no']}, "
          f"geç kopya {bilgi['gec_kopya']} | Olay: tamam {bilgi['tamam_olay']}, "
          f"eksik {bilgi['eksik_olay']}")
    f = deneme.en_buyuk_farklar()
    if f["fark_tepe_g"] is not None:
        print(f"Kart-bilgisayar en büyük farklar: tepe {f['fark_tepe_g']:.4f} g, "
              f"HIC15 {f['fark_hic15']:.3f}, Δv {f['fark_delta_v_m_s']:.4f} m/s, "
              f"süre {f['fark_sure_us']:.1f} µs")
    if f["yazilim_gecikme_ms"] is not None:
        print(f"Yazılım gecikmesi (son paketin okunmasından sonucun yazılmasına), en kötü: "
              f"{f['yazilim_gecikme_ms']:.1f} ms")
    print(f"Yazıldı: {deneme.olaylar_yolu}, {deneme.ham_yolu}, {deneme.sayac_yolu}")


if __name__ == "__main__":
    main()
