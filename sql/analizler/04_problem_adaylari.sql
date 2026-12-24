-- ITIL problem yönetimi: bir varlık, bir haftada kendi haftalık ortalamasının
-- en az 3 katı ve en az 6 kayıt üretiyorsa kök nedeni aranacak bir problem adayıdır.
WITH haftalik AS (
    SELECT varlik, kategori,
           CAST((julianday(acilis) - julianday('2026-01-01')) / 7 AS INTEGER) AS hafta,
           COUNT(*) AS kayit
    FROM v_kayit
    GROUP BY varlik, kategori, hafta
),
donem AS (
    SELECT (julianday((SELECT tarih FROM rapor)) - julianday('2026-01-01')) / 7 AS hafta_sayisi
),
oran AS (
    SELECT h.*, SUM(kayit) OVER (PARTITION BY varlik, kategori) / d.hafta_sayisi AS haftalik_ort
    FROM haftalik h CROSS JOIN donem d          -- kayıtsız haftalar da ortalamaya girer
)
SELECT varlik, kategori,
       date('2026-01-01', '+' || (hafta * 7) || ' days') AS hafta_baslangici,
       kayit,
       ROUND(haftalik_ort, 1)         AS haftalik_ort,
       ROUND(kayit / haftalik_ort, 1) AS kat
FROM oran
WHERE kayit >= 6 AND kayit >= 3 * haftalik_ort
ORDER BY kat DESC;
