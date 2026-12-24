-- Açık kayıtlar ne zamandır bekliyor?
SELECT oncelik,
       COUNT(*)                                       AS acik,
       SUM(yas_gun < 3)                               AS "0-3 gün",
       SUM(yas_gun >= 3 AND yas_gun < 7)              AS "3-7 gün",
       SUM(yas_gun >= 7)                              AS "7+ gün",
       SUM(sla_ihlali)                                AS sla_asilmis
FROM (
    SELECT oncelik, sla_ihlali,
           julianday((SELECT tarih FROM rapor)) - julianday(acilis) AS yas_gun
    FROM v_kayit
    WHERE cozum IS NULL
)
GROUP BY oncelik
ORDER BY oncelik;
