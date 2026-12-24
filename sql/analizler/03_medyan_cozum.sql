-- Medyan çözüm süresi: ortalama, birkaç çok uzun kayıttan etkilenir.
-- Her SQLite derlemesinde hazır medyan yoktur; burada pencere fonksiyonuyla hesaplanır.
WITH sirali AS (
    SELECT oncelik, hedef_saat, cozum_saat,
           ROW_NUMBER() OVER (PARTITION BY oncelik ORDER BY cozum_saat) AS n,
           COUNT(*)     OVER (PARTITION BY oncelik)                     AS toplam,
           AVG(cozum_saat) OVER (PARTITION BY oncelik)                  AS ort
    FROM v_kayit
    WHERE cozum IS NOT NULL
)
SELECT oncelik, hedef_saat, toplam AS cozulen_kayit,
       ROUND(AVG(cozum_saat), 1) AS medyan_saat,
       ROUND(MAX(ort), 1)        AS ortalama_saat
FROM sirali
WHERE n IN ((toplam + 1) / 2, (toplam + 2) / 2)
GROUP BY oncelik, hedef_saat, toplam
ORDER BY oncelik;
