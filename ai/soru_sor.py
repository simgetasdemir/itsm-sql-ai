"""Türkçe soruyu Claude ile SQL'e çevirir, yalnızca okuma izniyle çalıştırır.

Kullanım: ANTHROPIC_API_KEY=... python -m ai.soru_sor "En çok hangi tedarikçi SLA aşıyor?"
"""
import os
import sqlite3
import sys
from pathlib import Path

KOK = Path(__file__).parent.parent
IZINLI = {sqlite3.SQLITE_SELECT, sqlite3.SQLITE_READ, sqlite3.SQLITE_FUNCTION}
AZAMI_SATIR = 50
AZAMI_ADIM = 200  # x 100.000 SQLite işlemi; sonsuz sorguyu keser

SISTEM = """Bir ITSM veritabanı için SQLite sorgusu yazıyorsun.
Yalnızca tek bir SELECT (veya WITH ... SELECT) döndür; açıklama ve kod bloğu işareti ekleme.
Raporlama için v_kayit görünümünü tercih et. "Bugün" için rapor.tarih değerini kullan.
Soru bu şemayla yanıtlanamıyorsa tam olarak YANITLANAMAZ yaz.

Şema:
"""


def guvenli_calistir(sql, yol=KOK / "itsm.db"):
    """Modelin ürettiği SQL'e güvenilmez: salt okunur bağlantı + izin listesi + süre sınırı."""
    db = sqlite3.connect(f"{Path(yol).resolve().as_uri()}?mode=ro", uri=True)
    try:
        db.set_authorizer(lambda islem, *_: sqlite3.SQLITE_OK if islem in IZINLI else sqlite3.SQLITE_DENY)
        kalan = [AZAMI_ADIM]

        def say():
            kalan[0] -= 1
            return kalan[0] < 0

        db.set_progress_handler(say, 100_000)
        imlec = db.execute(sql)
        if imlec.description is None:
            raise ValueError("Sorgu sonuç döndürmüyor.")
        return [s[0] for s in imlec.description], imlec.fetchmany(AZAMI_SATIR)
    finally:
        db.close()


def sql_uret(soru):
    import anthropic

    yanit = anthropic.Anthropic().messages.create(
        model=os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-6"),
        max_tokens=1500,
        system=SISTEM + (KOK / "sql/sema.sql").read_text(encoding="utf-8"),
        messages=[{"role": "user", "content": soru}],
    )
    return "".join(p.text for p in yanit.content if p.type == "text").strip()


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sql = sql_uret(" ".join(sys.argv[1:]))
    if sql == "YANITLANAMAZ":
        sys.exit("Bu soru eldeki veriyle yanıtlanamıyor.")
    print(sql, "\n")
    basliklar, satirlar = guvenli_calistir(sql)
    print(" | ".join(basliklar))
    for s in satirlar:
        print(" | ".join(map(str, s)))


if __name__ == "__main__":
    main()
