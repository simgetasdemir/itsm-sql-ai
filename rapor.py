"""sql/analizler altındaki sorguları çalıştırır, sonuçları sonuclar/sql_raporu.md dosyasına yazar."""
import sqlite3
from pathlib import Path

KOK = Path(__file__).parent


def tablo(imlec):
    basliklar = [s[0] for s in imlec.description]
    satirlar = [["" if h is None else str(h) for h in s] for s in imlec]
    return "\n".join("| " + " | ".join(s) + " |" for s in [basliklar, ["---"] * len(basliklar), *satirlar])


def main():
    db = sqlite3.connect(KOK / "itsm.db")
    parcalar = ["# SQL analiz sonuçları", "Veri sentetiktir. `python rapor.py` ile yeniden üretilir."]
    for dosya in sorted((KOK / "sql/analizler").glob("*.sql")):
        sql = dosya.read_text(encoding="utf-8")
        soru = " ".join(s[3:] for s in sql.splitlines() if s.startswith("-- "))
        parcalar += [f"## {dosya.stem}", soru, tablo(db.execute(sql))]
    metin = "\n\n".join(parcalar) + "\n"
    (KOK / "sonuclar").mkdir(exist_ok=True)
    (KOK / "sonuclar/sql_raporu.md").write_text(metin, encoding="utf-8")
    print(metin)


if __name__ == "__main__":
    main()
