# SQL analiz sonuçları

Veri sentetiktir. `python rapor.py` ile yeniden üretilir.

## 01_tedarikci_sla

Hangi tedarikçi SLA hedefini ne kadar tutturuyor?

| tedarikci | kayit | sla_uyum_yuzde | ort_cozum_saat | yeniden_acilma_yuzde | sira |
| --- | --- | --- | --- | --- | --- |
| Tedarikçi A | 387 | 89.7 | 16.0 | 2.6 | 1 |
| Tedarikçi B | 523 | 81.5 | 20.5 | 5.7 | 2 |
| Tedarikçi C | 313 | 68.1 | 28.7 | 5.4 | 3 |

## 02_aylik_trend

Aylık kayıt sayısı ve SLA uyumu; önceki aya göre değişim (LAG)

| ay | kayit | kayit_degisim | sla_uyum_yuzde | uyum_degisim_puan |
| --- | --- | --- | --- | --- |
| 2026-01 | 197 |  | 83.2 |  |
| 2026-02 | 207 | 10 | 80.7 | -2.6 |
| 2026-03 | 190 | -17 | 82.1 | 1.4 |
| 2026-04 | 224 | 34 | 81.7 | -0.4 |
| 2026-05 | 232 | 8 | 79.3 | -2.4 |
| 2026-06 | 173 | -59 | 76.3 | -3.0 |

## 03_medyan_cozum

Medyan çözüm süresi: ortalama, birkaç çok uzun kayıttan etkilenir. Her SQLite derlemesinde hazır medyan yoktur; burada pencere fonksiyonuyla hesaplanır.

| oncelik | hedef_saat | cozulen_kayit | medyan_saat | ortalama_saat |
| --- | --- | --- | --- | --- |
| P1 | 4 | 65 | 1.5 | 2.2 |
| P2 | 8 | 192 | 3.7 | 5.1 |
| P3 | 24 | 604 | 11.2 | 15.3 |
| P4 | 72 | 323 | 33.5 | 45.5 |

## 04_problem_adaylari

ITIL problem yönetimi: bir varlık, bir haftada kendi haftalık ortalamasının en az 3 katı ve en az 6 kayıt üretiyorsa kök nedeni aranacak bir problem adayıdır.

| varlik | kategori | hafta_baslangici | kayit | haftalik_ort | kat |
| --- | --- | --- | --- | --- | --- |
| YEDEK-01 | Sunucu | 2026-05-14 | 12 | 1.9 | 6.3 |
| SAP-PRD | SAP | 2026-04-09 | 19 | 3.4 | 5.5 |
| SW-KAT2 | Ağ | 2026-04-09 | 6 | 1.7 | 3.4 |

## 05_acik_kayit_yaslandirma

Açık kayıtlar ne zamandır bekliyor?

| oncelik | acik | 0-3 gün | 3-7 gün | 7+ gün | sla_asilmis |
| --- | --- | --- | --- | --- | --- |
| P2 | 4 | 0 | 1 | 3 | 4 |
| P3 | 20 | 6 | 3 | 11 | 16 |
| P4 | 15 | 5 | 2 | 8 | 10 |
