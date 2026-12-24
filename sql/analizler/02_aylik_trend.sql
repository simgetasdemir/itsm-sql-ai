-- Aylık kayıt sayısı ve SLA uyumu; önceki aya göre değişim (LAG)
WITH aylik AS (
    SELECT strftime('%Y-%m', acilis)     AS ay,
           COUNT(*)                      AS kayit,
           100.0 * AVG(1 - sla_ihlali)   AS uyum
    FROM v_kayit
    GROUP BY ay
)
SELECT ay, kayit,
       kayit - LAG(kayit) OVER (ORDER BY ay)           AS kayit_degisim,
       ROUND(uyum, 1)                                  AS sla_uyum_yuzde,
       ROUND(uyum - LAG(uyum) OVER (ORDER BY ay), 1)   AS uyum_degisim_puan
FROM aylik
ORDER BY ay;
