# Kawayr v0.2.0

Kablo kesiti ve gerilim düşümü ön hesabı, kablo aile kataloğu, üretici verisiyle çok kriterli karşılaştırma ve CSV raporu için açık kaynak Python aracı. Eğitim ve ön tasarım amaçlıdır; gerçek tesisat uygunluk belgesi değildir.

## Başlatma

Python 3.9+ ile proje klasöründe:

```sh
python -m kawayr --power 5000 --voltage 230 --length 30 --system single --limit 3
python -m kawayr.design families
python -m pip install -r requirements-ui.txt
python -m streamlit run app.py
python -m unittest discover -s tests -v
```

İlk komut yalnızca gerilim düşümü hesabı yapar. Tarayıcı arayüzünde doğrulanmış üretici CSV dosyasını yükleyerek kabloları karşılaştırabilirsiniz. `examples/catalog_template.csv` boş şablondur. `examples/synthetic_catalog.csv` yalnızca yapay test verisidir; tesisatta kullanılmaz. İngilizce README tüm sütunların anlamlarını ve örnek komutu açıklar.

## Özellikler

- 39 kablo ailesi; 0,5–1000 mm² genel kesit listesi (her tipte mevcut olduğu anlamına gelmez).
- DC, tek faz, dengeli üç faz; bakır/alüminyum; güç faktörü, verim, talep katsayısı.
- Sıcaklığa bağlı direnç, AC reaktansı, gerilim düşümü, üst devreden gelen düşüm ve I²R kaybı.
- Üretici verisiyle akım taşıma kapasitesi, doğrulanmış düzeltme katsayıları, minimum kesit, kesici akım koordinasyonu, adyabatik kısa devre dayanımı.
- Eksik veri `unknown`, eksik değerlendirme `incomplete` olarak görünür; başarısız kontroller ayrı listelenir.

## Sınırlamalar

Katalog tip isimleri içerir, doğrulanmış ampacity tablosu içermez. Kablo verisi, montaj yöntemi, ortam/gruplama katsayıları, kesici özellikleri, I²t ve k değeri kullanıcı tarafından güvenilir kaynaklardan girilir. OG, solar, EV, kontrol, haberleşme ve fiber tipleri yalnızca katalog referansıdır; gelişmiş algoritma alçak gerilim güç devreleriyle sınırlıdır. `passes_model_checks` yalnızca girilen verilerle model kontrollerinin geçildiğini bildirir, güvenli tesisat anlamına gelmez. Harmonikler, dengesiz sistemler, PE/nötr, açma süresi, kesme kapasitesi, toprak arıza çevrimi, mekanik ve yangın gereklilikleri ve yerel yönetmelikler ayrıca değerlendirilmelidir. Gerçek tesisatta yetkin mühendis kontrolü gerekir. Standart uygunluğu ve saha doğrulaması yapılmadı.
