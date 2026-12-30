# BeatBazaar

BeatBazaar, kendi ürettiği parçaları tanıtmak ve pazarlamak isteyen küçük çaplı müzisyenler için bir müzik pazarı projesi. Fikir, bir müzisyenin parçasını ilan olarak ekleyebilmesi ve o parçayla ilgilenen kişilerin müzisyene ulaşabilmesi.

## Konu, amaç ve kapsam

Bir beatmaker parçasını bitirdikten sonra onu nerede paylaşacağına ve ilgilenebilecek kişilere nasıl duyuracağına da karar veriyor. BeatBazaar bu noktadan yola çıkıyor. Amaç, Türkiye’de üretim ve tanıtım işlerini kendisi yürüten yetişkin müzisyenlerin yaşadığı güçlükleri incelemek ve buna göre bir site taslağı hazırlamak. Projede “küçük çaplı” ifadesi için bir gelir veya takipçi sınırı belirlenmedi. BeatStars ve Bandcamp, incelenen mevcut platform örnekleri. [BeatStars](https://www.beatstars.com/) · [Bandcamp](https://bandcamp.com/about)

## Araştırma sorusu

Türkiye'de kendi müzik içeriklerini üreten ve pazarlama işlerini kendisi yürüten yetişkin kişiler, dijital tanıtım ve pazarlamada hangi zorlukları yaşıyor ve BeatBazaar'dan hangi özellikleri bekliyor?

### Konuyu belirlerken düşünülen üç soru

1. Bağımsız müzik üreticileri içeriklerini tanıtırken hangi zorlukları yaşıyor?
2. Bir müzik pazarında hangi özelliklerin bulunmasını istiyorlar?
3. Alıcıya ulaşmakta zorlanan kişiler böyle bir platformu denemeye daha mı istekli?

### İlk plandaki alt sorular

1. Katılımcılar içeriklerini tanıtmak ve pazarlamak için hangi platformları kullanıyor?
2. Son üç ayda içeriklerini duyururken, alıcı bulurken ve alıcıyla iletişim kurarken ne kadar zorlandılar?
3. Bir müzik pazarında hangi özellikleri daha önemli buluyorlar?
4. Alıcıya ulaşma zorluğu ile platformu deneme isteği arasında bir ilişki var mı?

İlk hipotez (H1), alıcıya ulaşmakta daha fazla zorlanan kişilerin BeatBazaar’ı denemeye daha istekli olacağıydı. Sıfır hipotezi (H0), bu iki durum arasında ilişki olmadığıydı. MIRA’da bu iki soru birlikte sorulmadığı için bu ilişkiyi test edecek veri bulunmuyor. Türkiye’de hangi özelliklerin istendiği de açık bir araştırma sorusu olarak kalıyor.

## 3. hafta – Literatür ve veri seçimi

Ayrıntılı kaynak notları [literatur](literatur) dosyasında yer alıyor.

| Çalışma | Neyi incelemiş? | BeatBazaar için ne anlatıyor? |
|---|---|---|
| [Arıcı ve Akmanlı, 2017](https://dergipark.org.tr/tr/pub/teke/article/344482) | 38 müzisyene eserlerini paylaştıkları platformlar hakkında sorular sormuşlar. | Cevapların kişi sayısı ve yüzdeyle karşılaştırılması, Colab analizine örnek oldu. |
| [Sezgin ve arkadaşları, 2024](https://dergipark.org.tr/tr/download/article-file/3550570) | Türkiye’de bağımsız müzisyenlerle dijital platformlardaki deneyimleri üzerine görüşmüşler. | Müzisyenlerin dinleyiciye ulaşmak için tanıtıma ve dijital becerilerine zaman ayırdıklarını anlatıyor. |
| [Ng ve Gamble, 2026](https://doi.org/10.1177/14614448241295304) | Hip-hop üreticilerinin beat hazırlamanın yanında sosyal medyada tanıtımı nasıl yürüttüğünü incelemişler. | Parçayı üretmek ve onu dinleyiciye duyurmak için harcanan emeği ayrı ayrı ele alıyor. |

Araştırmada hazır anket cevapları incelendi. Bu yönteme ikincil veri analizi deniyor. 2018’de ABD’de 1.227 müzisyen ve bestecinin katıldığı MIRA anketi, katılımcılara müziklerini tanıtırken hangi platformları önemli bulduklarını soruyor. Bu soru BeatBazaar’ın tanıtım konusuyla ilgili. Puanlar yorumlanırken katılımcıların o dönemdeki görüşlerini yansıttığı varsayıldı. [MIRA veri kaynağı](https://psrc.princeton.edu/news/mira-survey-musicians-april-june-2018) · [Anket formu, s. 18–20](https://psrc.princeton.edu/document/119)

## Tasarım diyagramları

Sistemin aktörleri, veri modeli ve ilgi talebi akışı aşağıdaki UML diyagramlarında gösteriliyor:

- [Kullanım durumu diyagramı](use_case.png)
- [Sınıf diyagramı](class_diagram.png)
- [Etkinlik diyagramı](activity_diagram.png)

## Google Colab analizi

MIRA’nın **M2a** sorusu Google Colab’da Python ve pandas ile incelendi. Veri dosyasında 1.227 kayıt vardı. Facebook, Instagram ve YouTube’un üçüne de 1–5 arasında puan veren **1.212 kişi** karşılaştırmaya alındı. Aşağıdaki yüzdelerin her biri bu 1.212 kişi üzerinden hesaplandı. **4** “çok önemli”, **5** “son derece önemli” anlamına geliyor.

| Platform | 4 veya 5 veren kişi sayısı | 1.212 kişi içindeki oranı |
|---|---:|---:|
| Facebook | 433 | %35,7 |
| Instagram | 268 | %22,1 |
| YouTube | 428 | %35,3 |

Facebook ve YouTube’un oranları birbirine yakın çıktı. Instagram’ın oranı ikisinden de düşüktü. Katılımcılar üç platforma toplam **1.129 kez** yüksek puan verdi. Kişi başına yüksek puan verilen platform sayısı **0 ile 3** arasında değişti ve ortalama **0,93** oldu. Çizgi grafiğindeki en büyük grubu, üç platformun hiçbirine yüksek puan vermeyen **598 kişi** oluşturuyor.

Sütun grafiği platform başına **yüzdeyi**, çizgi grafiği ise sıfır, bir, iki veya üç platforma yüksek puan veren **kişi sayısını** gösteriyor. Bu verilerle Türkiye’de kaç müzisyenin BeatBazaar kullanacağını söylemek mümkün değil.

- [Analiz not defteri](notebooks/BeatBazaar_Hafta6_MIRA.ipynb)
- [Platformların tanıtımdaki önemi – sütun grafiği](outputs/platform_onem_yuzdeleri.png)
- [Kişi başına yüksek puan verilen platform sayısı – çizgi grafiği](outputs/yuksek_puan_dagilimi.png)

Analizi tekrarlamak için Princeton sayfasından indirilen `mira_survey_of_musicians_public_use.dta` dosyası Colab’da `/content/` klasörüne yüklenip hücreler sırayla çalıştırılabilir. Araştırma planındaki diğer konu, **M3** sorusunda kayıt, prodüksiyon ve dijital yayın telifinden gelir bildirenlerin oranları. Bu karşılaştırma sonraki çalışma için planlandı.

## Web prototipi ve kurulum

UML diyagramlarına uygun olarak Python ve Flask ile yerel bir web prototipi hazırlandı (`app/`). Prototip oturum belleğinde çalışıyor; gerçek ödeme veya üyelik sistemi içermiyor.

Mevcut özellikler:
- Üreticinin başlık, tür, BPM (40–300), gösterim fiyatı ve isteğe bağlı ses önizleme bağlantısıyla ilan eklemesi
- Ziyaretçinin ilanları anahtar kelime, tür, BPM aralığı ve sıralama seçeneğine göre filtrelemesi
- İlan detayında ses bağlantısı varsa önizleme dinlenmesi, yoksa önizlemenin gizlenmesi
- Ziyaretçinin 1–500 karakter arası ilgi talebi göndermesi ve üreticinin kendi ilanlarına gelen talepleri `goruntulendi` olarak işaretlemesi

### Kullanılan kütüphaneler

- `Flask` (web arayüzü ve JSON API)
- `pytest` ve `pytest-cov` (otomatik testler ve kapsam ölçümü)
- Colab analizi için `pandas` ve `matplotlib`

### Kurulum ve çalıştırma

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS / Linux:
# source .venv/bin/activate

pip install -r requirements.txt
python -m app.main
```

Uygulama başladıktan sonra tarayıcıda `http://127.0.0.1:5000` adresi açılabilir. Örnek demo ilanlar ve üretici kayıtları uygulama açılırken otomatik yüklenir.

## Testler

Projede birim, entegrasyon, sistem, kara kutu (sınır değer / eşdeğer bölümlendirme) ve beyaz kutu (dal kapsamı) testleri `pytest` ile yazıldı (`tests/test_beatbazaar.py`).

Testleri çalıştırmak için:

```bash
pytest -v --cov=app --cov-branch
```

| Kod | Kapsam | Özet |
|---|---|---|
| TS-01 | Sınır değer (Birim) | BPM (40–300) ve negatif olmayan fiyat doğrulaması |
| TS-02 | Arama ve sıralama | Türkçe karakter (`İ/ı`) duyarsız arama ve BPM aralığı filtresi |
| TS-03 | Koşullu önizleme (Beyaz kutu) | Ses bağlantısı varsa `<audio>` gösterimi, yoksa gizlenmesi |
| TS-04 | İlgi talebi doğrulama | Kırpma sonrası 1–500 karakter sınırı kontrolü |
| TS-05 | Talep akışı (Entegrasyon) | Üretici izolasyonu ve `yeni` → `goruntulendi` durum geçişi |
| TS-06 | Güvenlik | HTML XSS kaçışı ve `javascript:` önizleme URL’lerinin reddi |
| TS-07 | Uçtan uca sistem | İlan ekleme → talep gönderme → API kontrolü ve yanıt süresi |

## Ekip

**Fuat Tokur (fuatans)** ve **Mert Can Yılmaz (mert0724)** araştırma, kaynak inceleme, görev planlama, veri analizi, tasarım, test ve raporlama işlerini birlikte yönetiyor.
