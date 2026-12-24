-- ITSM destek kaydı veritabanı (SQLite)
PRAGMA foreign_keys = ON;

CREATE TABLE tedarikci (
    id  INTEGER PRIMARY KEY,
    ad  TEXT NOT NULL UNIQUE
);

CREATE TABLE kategori (
    id            INTEGER PRIMARY KEY,
    ad            TEXT NOT NULL UNIQUE,
    tedarikci_id  INTEGER NOT NULL REFERENCES tedarikci(id)
);

-- Öncelik başına hedef çözüm süresi
CREATE TABLE sla (
    oncelik      TEXT PRIMARY KEY CHECK (oncelik IN ('P1','P2','P3','P4')),
    hedef_saat   INTEGER NOT NULL CHECK (hedef_saat > 0)
);

CREATE TABLE kayit (
    id               INTEGER PRIMARY KEY,
    kategori_id      INTEGER NOT NULL REFERENCES kategori(id),
    oncelik          TEXT NOT NULL REFERENCES sla(oncelik),
    varlik           TEXT NOT NULL,              -- etkilenen sunucu / cihaz / uygulama
    aciklama         TEXT NOT NULL,
    acilis           TEXT NOT NULL,              -- 'YYYY-MM-DD HH:MM:SS'
    cozum            TEXT,                       -- NULL: hâlâ açık
    yeniden_acildi   INTEGER NOT NULL DEFAULT 0 CHECK (yeniden_acildi IN (0,1)),
    CHECK (cozum IS NULL OR cozum >= acilis)
);

CREATE INDEX ix_kayit_kategori ON kayit(kategori_id, acilis);
CREATE INDEX ix_kayit_varlik   ON kayit(varlik, acilis);

-- Raporların ortak tabanı: çözüm süresi ve SLA durumu tek yerde hesaplanır.
-- Açık kayıtlar, hedef süreleri rapor tarihinde dolmuşsa ihlal sayılır.
CREATE TABLE rapor (tarih TEXT NOT NULL);

CREATE VIEW v_kayit AS
SELECT k.id, c.ad AS kategori, t.ad AS tedarikci, k.oncelik, k.varlik,
       k.acilis, k.cozum, k.yeniden_acildi, s.hedef_saat,
       (julianday(k.cozum) - julianday(k.acilis)) * 24 AS cozum_saat,
       (julianday(COALESCE(k.cozum, r.tarih)) - julianday(k.acilis)) * 24
           > s.hedef_saat AS sla_ihlali
FROM kayit k
JOIN kategori  c ON c.id = k.kategori_id
JOIN tedarikci t ON t.id = c.tedarikci_id
JOIN sla       s ON s.oncelik = k.oncelik
CROSS JOIN rapor r;
