"""Sentetik ITSM verisi üretir -> itsm.db. Gerçek kişi, şirket ya da kayıt içermez."""
import random
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

from ai.ornekler import ORNEKLER

KOK = Path(__file__).parent
RAPOR = datetime(2026, 7, 1)
BASLANGIC = datetime(2026, 1, 1)
SLA = {"P1": 4, "P2": 8, "P3": 24, "P4": 72}
TEDARIKCI = {"Tedarikçi A": 0.75, "Tedarikçi B": 1.0, "Tedarikçi C": 1.35}  # hız çarpanı
KATEGORI = {  # kategori: (tedarikçi, varlıklar, ağırlık)
    "Ağ": ("Tedarikçi A", ["SW-KAT2", "SW-MERKEZ", "FW-01", "AP-LOBI"], 18),
    "E-posta": ("Tedarikçi A", ["MAIL-01", "MAIL-02"], 15),
    "Erişim": ("Tedarikçi B", ["AD-01", "PORTAL", "DOSYA-01"], 27),
    "Donanım": ("Tedarikçi B", ["YAZICI-3", "NB-HAVUZ", "DOSYA-02"], 16),
    "SAP": ("Tedarikçi C", ["SAP-PRD", "SAP-QAS"], 14),
    "Sunucu": ("Tedarikçi C", ["DB-01", "APP-01", "APP-02", "YEDEK-01"], 10),
}
# Bilerek yerleştirilen iki tekrarlayan sorun; 04 numaralı sorgu bunları bulmalı.
# (kategori, varlık, açıklama, başlangıç günü, kayıt sayısı)
PROBLEMLER = [
    ("SAP", "SAP-PRD", "E-fatura entegrasyonunda belgeler kuyrukta kaldı", 98, 14),
    ("Sunucu", "YEDEK-01", "Gece yedeği başarısız tamamlandı", 133, 9),
]


def uret(yol=KOK / "itsm.db", adet=1200, tohum=42):
    r = random.Random(tohum)
    Path(yol).unlink(missing_ok=True)
    db = sqlite3.connect(yol)
    db.executescript((KOK / "sql/sema.sql").read_text(encoding="utf-8"))
    db.execute("INSERT INTO rapor VALUES (?)", (str(RAPOR),))
    db.executemany("INSERT INTO sla VALUES (?,?)", SLA.items())
    ted = {ad: i for i, ad in enumerate(TEDARIKCI, 1)}
    db.executemany("INSERT INTO tedarikci VALUES (?,?)", [(i, a) for a, i in ted.items()])
    kat = {ad: i for i, ad in enumerate(KATEGORI, 1)}
    db.executemany("INSERT INTO kategori VALUES (?,?,?)",
                   [(i, a, ted[KATEGORI[a][0]]) for a, i in kat.items()])

    dakika = int((RAPOR - BASLANGIC).total_seconds() // 60)
    satirlar = []
    for _ in range(adet):
        k = r.choices(list(KATEGORI), [v[2] for v in KATEGORI.values()])[0]
        tedarikci, varliklar, _w = KATEGORI[k]
        onc = r.choices(list(SLA), [5, 15, 50, 30])[0]
        varlik = r.choice(varliklar)
        acilis = BASLANGIC + timedelta(minutes=r.randrange(dakika))
        saat = SLA[onc] * TEDARIKCI[tedarikci] * r.lognormvariate(-0.75, 0.75)
        cozum = acilis + timedelta(hours=saat)
        # Son 45 günün kayıtlarından bir kısmı beklemede kalmış olsun
        acik = cozum >= RAPOR or (acilis > RAPOR - timedelta(days=45) and r.random() < 0.08)
        satirlar.append((kat[k], onc, varlik, r.choice(ORNEKLER[k]).format(v=varlik),
                         str(acilis), None if acik else cozum.strftime("%Y-%m-%d %H:%M:%S"),
                         int(not acik and r.random() < 0.05 * TEDARIKCI[tedarikci])))
    for k, varlik, metin, gun, n in PROBLEMLER:
        for _ in range(n):
            acilis = BASLANGIC + timedelta(days=gun, minutes=r.randrange(5 * 1440))
            cozum = acilis + timedelta(hours=r.uniform(2, 20))
            satirlar.append((kat[k], "P2", varlik, metin, str(acilis),
                             cozum.strftime("%Y-%m-%d %H:%M:%S"), 0))
    satirlar.sort(key=lambda s: s[4])
    db.executemany("""INSERT INTO kayit (kategori_id, oncelik, varlik, aciklama, acilis, cozum, yeniden_acildi)
                      VALUES (?,?,?,?,?,?,?)""", satirlar)
    db.commit()
    db.close()
    return yol


if __name__ == "__main__":
    print("Oluşturuldu:", uret())
