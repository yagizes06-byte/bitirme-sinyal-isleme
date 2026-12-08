"""araclar/gercek_kart_deneme.py ve araclar/gurultu_analiz.py için kısa testler."""

import importlib.util
from pathlib import Path

import numpy as np

from darbe.simulator import SimulatorKaynak

KOK = Path(__file__).resolve().parents[1]


def _yukle(ad):
    spec = importlib.util.spec_from_file_location(ad, KOK / "araclar" / f"{ad}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_deneme_parca_crc_ve_fark(tmp_path):
    gk = _yukle("gercek_kart_deneme")
    k = SimulatorKaynak(tohum=3, ortalama_aralik_s=1.0, hareket_orani=0.0)
    akis = bytearray()
    t = 0.0
    while t < 6:
        akis += k.oku(t)
        t += 0.05
    akis[400] ^= 0xFF                                # bir çerçeveyi boz
    d = gk.Deneme(tmp_path, "t")
    satirlar = []
    for i in range(0, len(akis), 256):
        satirlar += d.besle(bytes(akis[i:i + 256]), i / 25600)
    satirlar += d.besle(b"", 100.0)
    assert d.ayr.sayac.crc_hatasi + d.ayr.sayac.cozum_hatasi >= 1 or d.ayr.sayac.atlanan_bayt > 0
    tamam = [s for s in satirlar if s["durum"] == "tamam"]
    assert tamam and all(s["alinan_parca"] == s["parca_toplam"] == 26 for s in tamam)
    f = d.en_buyuk_farklar()
    assert f["fark_tepe_g"] < 0.01 and f["fark_hic15"] < 0.06
    bilgi = d.sayaclari_yaz({})
    assert bilgi["tamam_olay"] == len(tamam)
    assert (tmp_path / "t_olaylar.csv").read_bytes().startswith(b"\xef\xbb\xbfolay_no;")


def test_gurultu_analizi(tmp_path):
    ga = _yukle("gurultu_analiz")
    r = np.random.default_rng(0)
    n = 3190 * 40
    x = np.round(r.normal([7, 9, 20], [1.5, 1.5, 1.5], (n, 3))).astype(int)
    yol = tmp_path / "g.csv"
    yol.write_text("# bilgi\nax,ay,az\n" + "\n".join(f"{a},{b},{c}" for a, b, c in x) +
                   f"\n# BITTI ornek: {n}, sure_ms: 40000, ornek/s: 3190.0, fifo_tasmasi: 0\n")
    ham, bitti, bozuk = ga.oku(yol)
    assert len(ham) == n and bitti["tasma"] == 0 and bozuk == 0
    s = ga.analiz(ham, bitti["hz"], 30.0)
    assert s["kullanilan_ornek"] == 3190 * 30
    assert abs(s["ort_z_lsb"] - 20) < 0.05 and abs(s["std_x_lsb"] - 1.5) < 0.1
