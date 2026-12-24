-- Hangi tedarikçi SLA hedefini ne kadar tutturuyor?
SELECT tedarikci,
       COUNT(*)                                        AS kayit,
       ROUND(100.0 * AVG(1 - sla_ihlali), 1)           AS sla_uyum_yuzde,
       ROUND(AVG(cozum_saat), 1)                       AS ort_cozum_saat,
       ROUND(100.0 * AVG(yeniden_acildi), 1)           AS yeniden_acilma_yuzde,
       RANK() OVER (ORDER BY AVG(1 - sla_ihlali) DESC) AS sira
FROM v_kayit
GROUP BY tedarikci
ORDER BY sira;
