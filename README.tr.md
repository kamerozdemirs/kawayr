# Kawayr

[![Tests](https://github.com/kamerozdemirs/kawayr/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/kamerozdemirs/kawayr/actions/workflows/tests.yml)

Kablo kesiti ve gerilim düşümü ön hesaplamaları için küçük bir Python aracı. Amaç, elektrik tesisatı tasarımını öğrenirken farklı kesitleri karşılaştırmayı kolaylaştırmak.

[English](README.md) | [Hesaplama yöntemleri ve veri biçimi](docs/reference.tr.md) | [Ayrıntılı veri sözleşmesi (EN)](docs/reference.md)

Python 3.9 veya üzeri ile:

```bash
python -m kawayr --power 5000 --voltage 230 --length 30 --system single --limit 3
python -m kawayr.design families
```

39 kablo ailesi sınıflandırılmıştır; bunlar doğrulanmış ürün akım tabloları değildir. Gelişmiş modül, alçak gerilim kablolarını kullanıcı tarafından sağlanan üretici verileriyle karşılaştırır. İsteğe bağlı arayüz: `python -m pip install -r requirements-ui.txt` ve `python -m streamlit run app.py`.

**Eğitim ve ön tasarım amaçlıdır.** Gerçek tesisat için kesin kesit önermez; sentetik verileri gerçek projelerde kullanma. İlgili standartlar, üretici verileri ve yetkin mühendis kontrolü gerekir. Eksik kontrol verileri başarı olarak gösterilmez. Testler: `python -m unittest discover -s tests -v`. MIT lisansı.

[Geliştirme notları (EN)](CONTRIBUTION_NOTES.md)
