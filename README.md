# ramazan-veri

Ramazan Defteri uygulaması için Diyanet namaz vakitleri.

- `vakitler/{diyanetIlceId}.json` — ilçe başına yıl sonuna kadar günlük vakitler
- `vakitler/manifest.json` — sürüm bilgisi (uygulama haftada bir kontrol eder)

Veriler GitHub Actions ile `namazvakitleri.diyanet.gov.tr` sayfalarından üretilir: Ocak ayında bütün ilçeler okunur (yeni yıl), diğer ayların 1-3.ünde 20 ilçeyle hızlı kontrol yapılır ve fark bulunursa tam okumaya geçilir. Actions → vakitler → Run workflow → "tam" ile elle tam okuma başlatılabilir
(`pipeline/build_vakitler.py`). Yayın adresi: https://cotyoragames.github.io/ramazan-veri/
