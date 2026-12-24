# ITSM kayıt analizi: SQL + yapay zeka

Bir BT destek ekibinin üç sorusunu yanıtlayan küçük, uçtan uca bir örnek proje:

1. **SQL:** Hangi tedarikçi SLA'yı aşıyor, hangi varlık tekrar tekrar sorun çıkarıyor?
2. **Makine öğrenmesi:** Türkçe yazılmış bir destek kaydı hangi ekibe gitmeli?
3. **Üretken yapay zeka:** SQL bilmeyen biri veritabanına Türkçe soru sorabilir mi, üstelik güvenle?

> Veri tamamen sentetiktir; gerçek kişi, şirket ya da destek kaydı içermez. Tedarikçi farkları ve iki tekrarlayan sorun veriye bilerek yerleştirildi. Kod Claude ile birlikte geliştirildi.

**Canlı site:** https://simgetasdemir.github.io/itsm-sql-ai/

## Çalıştırma

```bash
pip install -r requirements.txt
python uret.py                                      # itsm.db oluşturur
python rapor.py                                     # SQL raporları
python -m ai.siniflandir                            # modeli ölçer
python -m ai.siniflandir "vpn'e bağlanamıyorum"     # tek kayıt sınıflandırır
python site_verisi.py                               # docs/ altındaki sitenin verisini yeniler
python -m pytest
```

Türkçe soru sormak için bir Claude API anahtarı gerekir:

```bash
export ANTHROPIC_API_KEY=...
python -m ai.soru_sor "En çok hangi tedarikçi SLA aşıyor?"
```

## 1. SQL analizleri

Tüm çıktılar: [sonuclar/sql_raporu.md](sonuclar/sql_raporu.md)

| Sorgu | Soru | Kullanılan |
|---|---|---|
| `01_tedarikci_sla` | SLA uyumunda tedarikçi sıralaması | görünüm, `RANK` |
| `02_aylik_trend` | Aylık hacim ve uyum değişimi | CTE, `LAG` |
| `03_medyan_cozum` | Öncelik bazında medyan çözüm süresi | `ROW_NUMBER`, `PARTITION BY` |
| `04_problem_adaylari` | Olağandışı yoğunlaşan varlıklar (ITIL problem yönetimi) | zincir CTE, pencere toplamı |
| `05_acik_kayit_yaslandirma` | Açık kayıtların bekleme süresi | koşullu toplama |

- SLA hesabı tek bir görünümde (`v_kayit`) durur; bütün raporlar aynı tanımı kullanır. Süresi dolmuş açık kayıtlar da ihlal sayılır, yoksa hiç kapatılmayan kayıtlar uyum oranını iyi gösterirdi.
- `04`, yerleştirilen iki sorunu bulur (SAP-PRD ve YEDEK-01). SW-KAT2'yi de işaretler; o bir tesadüftür. Sorgu kesin hüküm değil, incelenecek aday listesi üretir.
- SLA takvim saatiyle hesaplanır; mesai saati ve tatil dikkate alınmaz.

## 2. Kayıt sınıflandırma

6 kategori, 150 elle yazılmış cümle, 5 katlı çapraz doğrulama:

| Yöntem | Doğruluk | Makro F1 |
|---|---|---|
| Anahtar kelime kuralı | %63 | 0,66 |
| TF-IDF (karakter n-gram) + lojistik regresyon | **%74** | **0,74** |

- **Veri sızıntısı önlendi:** Veritabanındaki kayıtlar aynı 150 cümleden türediği için kayıtları rastgele bölmek skoru şişirirdi. Ölçüm, modelin hiç görmediği cümlelerle yapılır.
- **Veri miktarı belirleyici oldu:** İlk 60 cümleyle model (%48) aynı cümlelerdeki basit kuralın (%62) gerisindeydi; 150 cümleyle öne geçti.
- %74, otomatik yönlendirme için yeterli değildir. Kullanılacaksa öneri göstermeli, kararı insana bırakmalıdır. Gerçek kayıtlarla yeniden ölçülmelidir.

## 3. Türkçe soru → SQL

Claude soruyu SQL'e çevirir. Modelin ürettiği sorguya güvenilmez, üç katmanla sınırlanır:

- veritabanı salt okunur açılır,
- SQLite yetkilendiricisi yalnızca okuma işlemlerine izin verir,
- çok uzun süren sorgu yarıda kesilir, en fazla 50 satır döner.

Testler `DROP`, `DELETE`, `ATTACH` ve ardışık komut denemelerinin reddedildiğini doğrular. Modelin yazdığı SQL'in *doğruluğu* henüz ölçülmedi; sonraki adım, yanıtı bilinen soru setiyle ölçmektir.
