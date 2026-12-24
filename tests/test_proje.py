import sqlite3
from datetime import datetime
from pathlib import Path
from statistics import median

import pytest

from ai.siniflandir import kucult
from ai.soru_sor import guvenli_calistir
from uret import PROBLEMLER, uret

SQL = Path(__file__).parent.parent / "sql/analizler"


@pytest.fixture(scope="module")
def yol(tmp_path_factory):
    return uret(tmp_path_factory.mktemp("db") / "t.db")


def analiz(yol, ad):
    return sqlite3.connect(yol).execute((SQL / ad).read_text(encoding="utf-8")).fetchall()


def test_medyan_python_ile_ayni(yol):
    ham = sqlite3.connect(yol).execute(
        "SELECT oncelik, acilis, cozum FROM kayit WHERE cozum IS NOT NULL").fetchall()
    for onc, _hedef, adet, med, _ort in analiz(yol, "03_medyan_cozum.sql"):
        sureler = [(datetime.fromisoformat(c) - datetime.fromisoformat(a)).total_seconds() / 3600
                   for o, a, c in ham if o == onc]
        assert adet == len(sureler)
        assert med == pytest.approx(median(sureler), abs=0.06)


def test_yerlestirilen_problemler_bulunur(yol):
    bulunan = {s[0] for s in analiz(yol, "04_problem_adaylari.sql")}
    assert {p[1] for p in PROBLEMLER} <= bulunan


def test_toplamlar_tutarli(yol):
    toplam = sqlite3.connect(yol).execute("SELECT COUNT(*) FROM kayit").fetchone()[0]
    assert sum(s[1] for s in analiz(yol, "01_tedarikci_sla.sql")) == toplam
    assert sum(s[1] for s in analiz(yol, "02_aylik_trend.sql")) == toplam


def test_okuma_calisir(yol):
    assert guvenli_calistir("WITH a AS (SELECT * FROM v_kayit) SELECT COUNT(*) FROM a", yol)[1] == [(1223,)]


@pytest.mark.parametrize("sql", [
    "DELETE FROM kayit", "DROP TABLE kayit", "UPDATE kayit SET oncelik='P1'",
    "SELECT 1; DROP TABLE kayit", "ATTACH DATABASE 'x.db' AS x", "PRAGMA table_info(kayit)",
    "WITH a AS (SELECT 1) DELETE FROM kayit",
])
def test_zararli_sorgu_reddedilir(yol, sql):
    with pytest.raises((sqlite3.Error, sqlite3.Warning)):
        guvenli_calistir(sql, yol)


def test_uzun_sorgu_kesilir(yol):
    with pytest.raises(sqlite3.OperationalError):
        guvenli_calistir("SELECT COUNT(*) FROM kayit a, kayit b, kayit c, kayit d", yol)


def test_turkce_kucultme():
    assert kucult("IŞIK İzin") == "ışık izin"
