"""Türkçe destek kaydını kategoriye ayırır ve modeli dürüstçe ölçer.

Veritabanındaki 1200+ kayıt yalnızca 150 farklı cümleden türetildi. Kayıtları rastgele
bölmek aynı cümleyi hem eğitime hem teste koyar ve skoru sahte biçimde %100'e çıkarır.
Bu yüzden ölçüm 150 benzersiz cümle üzerinde yapılır: test cümlesini model hiç görmemiştir.
"""
import json
import sys
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline

from ai.ornekler import ORNEKLER

ANAHTAR = {  # karşılaştırma noktası: basit anahtar kelime kuralı
    "Ağ": ["ağ", "vpn", "wifi", "internet", "bağlantı"],
    "E-posta": ["mail", "posta", "outlook"],
    "Donanım": ["yazıcı", "ekran", "monitör", "klavye", "bilgisayar"],
    "SAP": ["sap", "fatura", "sipariş", "stok"],
    "Sunucu": ["sunucu", "disk", "yedek", "servis"],
    "Erişim": ["şifre", "parola", "yetki", "hesap", "erişim"],
}


def kucult(m):
    """Python'un lower() işlevi Türkçe I/İ harflerini yanlış çevirir."""
    return m.replace("I", "ı").replace("İ", "i").lower()


def kural(m):
    m = kucult(m)
    puan = {k: sum(a in m for a in liste) for k, liste in ANAHTAR.items()}
    return max(puan, key=puan.get) if max(puan.values()) else "Erişim"  # en sık kategori


def model():
    # Karakter n-gramları Türkçe eklerle (sunucu, sunucusuna, sunucular) baş eder.
    return make_pipeline(
        TfidfVectorizer(preprocessor=kucult, analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True),
        LogisticRegression(C=10, max_iter=2000),
    )


def veri():
    # Varlık adları (SAP-PRD, SW-KAT2...) cevabı ele vermesin diye metinden çıkarılır.
    ciftler = [(c.replace("{v}", "").strip(), k) for k, cs in ORNEKLER.items() for c in cs]
    return [c for c, _ in ciftler], [k for _, k in ciftler]


def olc():
    x, y = veri()
    kat = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    tahmin = cross_val_predict(model(), x, y, cv=kat)
    kurallar = [kural(m) for m in x]
    print(classification_report(y, tahmin, zero_division=0))
    sonuc = {
        "cumle_sayisi": len(x),
        "kural_dogruluk": round(accuracy_score(y, kurallar), 3),
        "kural_makro_f1": round(f1_score(y, kurallar, average="macro"), 3),
        "model_dogruluk": round(accuracy_score(y, tahmin), 3),
        "model_makro_f1": round(f1_score(y, tahmin, average="macro"), 3),
    }
    Path("sonuclar").mkdir(exist_ok=True)
    Path("sonuclar/siniflandirma.json").write_text(json.dumps(sonuc, indent=2), encoding="utf-8")
    print(sonuc)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        m = model().fit(*veri())
        olasilik = m.predict_proba([" ".join(sys.argv[1:])])[0]
        for p, k in sorted(zip(olasilik, m.classes_), reverse=True)[:3]:
            print(f"{k}: %{100 * p:.0f}")
    else:
        olc()
