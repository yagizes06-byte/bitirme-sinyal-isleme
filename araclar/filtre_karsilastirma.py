"""
filtre_karsilastirma.py - Python tarafının filtreli ve filtresiz tepe ivme / HIC15 sonuçlarını
yazar. MATLAB çapraz doğrulama betiği (matlab/capraz_dogrulama.m) bu dosyayı okuyup kendi
bağımsız hesabıyla karşılaştırır.

Girdi : data\\ornek\\S00_20261116_120000_ham.csv ve _olaylar.csv (ya da --kayit ile verilen)
        -> iki program da AYNI CSV değerlerinden (g, 4 ondalık) hesap yapar.
Çıktı : aynı klasörde <kayit>_python_filtre.csv

Yöntem (README > Hesap yöntemi ile aynı):
  - bileşke = √(ax² + ay² + az²), yerçekimi çıkarılmaz
  - HIC15: dikdörtgen integral, en çok 15 ms, her örnek adımında
  - filtre: 4. derece Butterworth alçak geçiren, sıfır fazlı (ileri-geri), her eksene ayrı,
    bileşkeden ÖNCE uygulanır. Karşılaştırılan iki kesim frekansı: KESIMLER_HZ.

Çalıştırma (C:\\darbe_olcer, .venv açık):
    python araclar\\filtre_karsilastirma.py
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

KOK = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK / "src"))

from darbe.filtre import alcak_geciren                     # noqa: E402
from darbe.hesap import bileske, hic15                      # noqa: E402
from darbe.kayit import SeansKaydi, csv_oku, ham_ivme_oku, tr   # noqa: E402

KESIMLER_HZ = (500.0, 1000.0)      # karşılaştırılacak iki kesim frekansı (seçim, literatür değil)
VARSAYILAN = KOK / "data" / "ornek" / "S00_20261116_120000_olaylar.csv"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--kayit", default=str(VARSAYILAN), help="_olaylar.csv dosyası")
    a = ap.parse_args()
    olaylar_yolu = Path(a.kayit)
    taban = olaylar_yolu.name.replace("_olaylar.csv", "")
    ham = ham_ivme_oku(olaylar_yolu.with_name(taban + "_ham.csv"))

    basliklar = ["olay_no", "etiket", "py_tepe_g_ham", "py_hic15_ham"]
    for fc in KESIMLER_HZ:
        basliklar += [f"py_tepe_g_fc{fc:g}", f"py_hic15_fc{fc:g}"]
    satirlar = [basliklar]
    for r in csv_oku(olaylar_yolu):
        no = int(r["olay_no"])
        if no not in ham:
            continue                                   # eksik olay: ham veri yok
        a_g = ham[no]
        b = bileske(a_g)
        s = [tr(no), r.get("etiket", ""), tr(float(b.max()), 6),
             tr(hic15(b, yontem="dikdortgen").hic, 6)]
        for fc in KESIMLER_HZ:
            bf = bileske(alcak_geciren(a_g, fc))
            s += [tr(float(bf.max()), 6), tr(hic15(bf, yontem="dikdortgen").hic, 6)]
        satirlar.append(s)

    cikti = olaylar_yolu.with_name(taban + "_python_filtre.csv")
    SeansKaydi._yaz(cikti, satirlar, "w")
    print(f"Yazıldı: {cikti} ({len(satirlar) - 1} olay, kesimler {KESIMLER_HZ} Hz)")


if __name__ == "__main__":
    main()
