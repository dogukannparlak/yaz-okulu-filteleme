# Üniversite Scraper Projesi

Bu proje, [basarisiralamalari.com](https://www.basarisiralamalari.com/bilgisayar-muhendisligi-2024-basari-siralamasi-ve-taban-puanlari/) sitesinden bilgisayar mühendisliği programlarına ait verileri çekerek yaz okulu araştırmasını daraltmak amacıyla geliştirilmiştir.

## Amaç

Manuel olarak incelenmesi zor olan üniversite verilerini otomatik olarak çekmek, filtrelemek ve anlamlı hale getirerek:

- Sadece belirli kriterlere uyan programları görmek
- Şehir bazlı filtreleme yapmak
- Yaz okulu için uygun seçenekleri daraltmak

## Özellikler

- Web scraping ile veri çekme
- HTML tablosundan yapılandırılmış veri çıkarımı
- Sadece belirli kriterlere göre filtreleme:
  - Devlet üniversiteleri
  - İngilizce eğitim veren programlar
- Aynı üniversiteleri birleştirme ve veri temizleme
- Flask tabanlı web arayüzü
- Şehre göre filtreleme imkanı

## Proje Yapısı

```
.
├── app.py                # Flask uygulaması (scraping + route mantığı)
├── main.py               # Terminal üzerinden veri çekme scripti (bağımsız scraper)
├── university_utils.py   # Veri birleştirme ve temizleme fonksiyonları
├── templates/
│   └── index.html        # Web arayüzü
├── requirements.txt      # Gerekli Python paketleri
└── README.md             # Proje açıklaması
```

## Kurulum

```bash
git clone <repo-url>
cd yaz-okulu
pip install -r requirements.txt
```

## Çalıştırma

### Web arayüzü ile

```bash
python app.py
```

Tarayıcıda aç:

```
http://127.0.0.1:5000
```

### Terminal üzerinden veri çekme

```bash
python main.py
```

## Nasıl Çalışır?

1. Hedef URL'den HTML sayfası çekilir
2. BeautifulSoup ile tablo satırları parse edilir
3. İlgili kolonlar ayrıştırılır (her satırda 8+ sütun beklenir):
  - **Üniversite** (sütun 0) — ham metin; kurum adı ve fakülte bilgisi bu sütundan ayrıştırılır
  - **Fakülte** (sütun 0) — üniversite metninin ikinci satırından çıkarılır
  - **Şehir** (sütun 0) — üniversite metnindeki parantez içi ifadelerden çıkarılır; örneğin `(Ankara)`
  - **Bölüm** (sütun 1)
  - **Puan Türü** (sütun 2)
4. Filtre uygulanır:
  - "Devlet" içermeyenler elenir
  - "İngilizce" olmayan bölümler elenir
5. Veri normalize edilir ve tekrar eden kayıtlar birleştirilir (`university_utils.merge_universities`)
6. Web arayüzünde şehir seçimiyle filtrelenmiş ve alfabetik sıralanmış şekilde gösterilir

## Filtreleme

Web arayüzünde:

- Şehre göre filtreleme yapılabilir (dropdown ile)
- Veriler şehir ve üniversiteye göre alfabetik sıralanır

> **Not:** Birden fazla şehirde kampüsü olan üniversiteler tek bir kayıt olarak birleştirilir; dropdown'da şehir adları " / " ile ayrılmış şekilde görünür (örn. `Ankara / İstanbul`).

## Sınırlamalar

- Veri kaynağı değişirse scraper çalışmayabilir
- Sadece belirli bir bölüm (bilgisayar mühendisliği için yapılandırılmıştır 
- Site yapısına bağımlıdır (HTML parsing kırılgan olabilir)
- Tabloda hiç geçerli veri satırı bulunmazsa `max()` çağrısı hata verebilir
- `requirements.txt`'te paket sürümleri sabitlenmemiştir; farklı ortamlarda uyumsuzluk yaşanabilir

## Lisans

Bu proje eğitim ve kişisel kullanım amaçlıdır.