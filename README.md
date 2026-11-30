# ramazan-veri

Ramazan Defteri uygulaması için Diyanet namaz vakitleri.

- `vakitler/{diyanetIlceId}.json` — ilçe başına yıl sonuna kadar günlük vakitler
- `vakitler/manifest.json` — sürüm bilgisi (uygulama haftada bir kontrol eder)

Veriler her ayın 1-3'ünde GitHub Actions ile `namazvakitleri.diyanet.gov.tr` sayfalarından üretilir
(`pipeline/build_vakitler.py`). Yayın adresi: https://cotyoragames.github.io/ramazan-veri/
