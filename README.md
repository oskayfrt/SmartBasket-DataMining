# SmartBasket | Perakende analizi

**[Web sitesini aç](https://oskayfrt.github.io/SmartBasket-DataMining/)** · [Talep tahmini](https://oskayfrt.github.io/SmartBasket-DataMining/#tahmin) · [Kümeleme](https://oskayfrt.github.io/SmartBasket-DataMining/#kume) · [Sepet analizi](https://oskayfrt.github.io/SmartBasket-DataMining/#sepet)

UCI Online Retail verilerinde ürün talebini, ürün gruplarını ve birlikte satın alma örüntülerini 10 yöntemle inceleyen Türkçe web uygulaması. Python ile üretilmiş tarihsel sonuçlar tarayıcıda etkileşimli olarak keşfedilebilir. Çevrimdışı kullanım için SmartBasket.html dosyasını indirmek yeterlidir.

![SmartBasket ekran görüntüsü](preview.png)

## Talep yönü

Talep ölçüsü, ürünün görüldüğü aylık benzersiz fatura sayısıdır. Önceki ay en az 10 faturada yer alan ürünler değerlendirilir. Değişim ±%20 aralığındaysa sabit, bu aralığın dışında düşüş veya artış olarak etiketlenir. Girdi olarak önceki üç ayın sayıları, ardışık farklar, son ayın önceki aya oranı (paydaya 1 eklenir) ve üç aylık ortalama kullanılır.

Mart–Ekim 2011 hedef aylarından 8.351 ürün-ay gözlemiyle eğitim yapıldı. Kasım 2011 için 1.486 üründe tek dönemlik test yapıldı. Eksik Aralık 2011 tahmin deneyine alınmadı.

| Model | Doğruluk | Makro F1 |
|---|---:|---:|
| XGBoost | %55,72 | 0,399 |
| Random Forest | %55,79 | 0,392 |
| C4.5 | %29,48 | 0,289 |
| ID3 | %29,21 | 0,285 |
| KNN | %28,73 | 0,284 |
| Gini | %26,85 | 0,264 |
| Twoing | %26,45 | 0,263 |

Eğitimde en sık görülen sabit sınıfını her ürüne atamak testte %25,77 doğruluk verir. Kasımda 928 ürünün talebi arttı. Her ürün için artış tahmini bu ay %62,45 doğruluk ve 0,256 makro F1 verir. İki model de bu sabit artış kuralının doğruluğunun altında kalırken makro F1 açısından daha yüksek puan aldı. Bu deney ticari talep planlaması için yeterli güvenilirlik göstermiyor.

[Python uygulaması](models.py) ilk dört ağaç yönteminde yalnızca eğitim verisinden hesaplanan beşlik dilimleri kullanır. ID3 bilgi kazancını, sadeleştirilmiş C4.5 ortalama kazanç filtresiyle kazanç oranını, ikili karar ağaçları ise Twoing ve Gini ölçütlerini kullanır. Derinlik 6 ile sınırlıdır. C4.5 için sonradan budama uygulanmadı. KNN eğitim verisiyle standartlaştırılmış girdileri kullanır. Random Forest ve XGBoost için ayrı bir özellik kümesi kullanıldığından tablo algoritma ve özelliklerin ortak etkisini gösterir.

### Random Forest ve XGBoost karşılaştırması

[Hacim senaryoları ve model kodu](demand.py) · [Aylık ölçümler](models.json)

| Model | Temmuz–Ekim ortalama doğruluk | Kasım doğruluk | Kasım makro F1 |
|---|---:|---:|---:|
| XGBoost | %41,98 → %48,91 | %27,46 → %55,72 | 0,273 → 0,399 |
| Random Forest | %40,85 → %49,41 | %30,96 → %55,79 | 0,303 → 0,392 |

Her ayın eğitim penceresi bir önceki ayda biter. İlk sütunda dört aya eşit ağırlık verilir. Her ayda iyileşme yoktur. Örneğin Eylülde XGBoost doğruluğu %37,93'ten %37,55'e düştü. Kasım hataları geliştirme öncesinde incelendiği için sonuçlar geriye dönük ölçümlerdir. Bağımsız doğrulama için yeni bir tam ay gerekir.

Yeni özellikler ürünün geçmiş işlem payını, son 10 gündeki hareketi, aktif günleri ve medyan fiyatı kapsar. Hacim, ay içindeki benzersiz fatura-ürün çiftlerinin sayısıdır. Geçmiş eğitim örneklerinde ürünün pay değişimi korunur ve altı varsayımsal hacim çarpanı ile sınıf etiketleri yeniden üretilir. Bu örnekler yeni gözlem sayılmaz. Testte gerçek talep sınıfları aynen korunur.

Hacim iki ay arka arkaya aynı yönde hareket ettiğinde son iki aylık bileşik büyüme katsayısı 0,70–1,35 aralığına sınırlanır. Aksi durumda 1 kullanılır. Kasım için yalnızca Ağustos–Ekim verileriyle 1,303 katsayısı hesaplandı. Hacim eğiliminin tersine dönmesi tahminleri zayıflatabilir.

## Ürün segmentasyonu

Aralık 2010 – Ekim 2011 aylık sepet sayıları log1p dönüşümünden sonra ay bazında standartlaştırıldı. Aynı 1.486 ürün dört kümeye ayrıldı.

| Yöntem | Küme büyüklükleri | Silüet |
|---|---|---:|
| K-Means | 567, 218, 329, 372 | 0,327 |
| Single Linkage (en yakın komşu) | 1.479, 5, 1, 1 | 0,056 |

Single Linkage zincirleme etkisiyle ürünlerin çoğunu tek kümede topladı. K-Means daha dengeli bir dağılım sağladı.

## Apriori ile sepet analizi
541.909 satış satırından 19.773 sepet elde edildi. 1 Ekim 2011 öncesindeki 14.201 sepetten 2.385 yönlü kural çıkarıldı. Sonraki 5.572 sepet değerlendirmeye ayrıldı.

| Yöntem | İsabet | İlk üç öneride isabet oranı |
|---|---:|---:|
| Apriori + popüler ürünler | 89.480 | %55,16 |
| Popüler ürünler | 75.603 | %46,60 |
| Apriori | 43.279 | %26,68 |

Her benzersiz test faturası ve ürün çifti bir denemedir. 162.230 denemenin her birinde tek ürün verildi. İlk üç öneriden en az biri aynı faturadaysa deneme başarılı sayıldı. Öneri üretilemeyen denemeler ve tek ürünlü sepetler paydada tutuldu. Büyük sepetler bu ölçümde daha fazla ağırlık taşır.

Apriori yalnızca 70.299 denemede öneri üretti. Karma yöntem eksik yerleri eğitim sepetlerinde en yaygın ürünlerle doldurur. Girdi ürünü ve tekrarlanan öneriler elenir. Karma yöntem ilk karşılaştırmadan sonra aynı test döneminde değerlendirildi. Sonuçlar keşif amaçlıdır.

Pembe puantiyeli ve kırmızı çantalar eğitim döneminde 661 sepette birlikte görüldü. Pembe çantadan kırmızıya güven %67,73, ters yönde %41,31 olarak hesaplandı. Birlikte görülme nedensellik göstermez.

## Yöntem

- İptaller, pozitif olmayan miktar ve fiyatlar, temel bilgileri eksik satırlar elenir. Stok kodu beş rakam ve isteğe bağlı harflerden oluşmalıdır. Bu filtre bazı gerçek ürünleri dışarıda bırakabilir.
- Fatura başına her ürün bir kez sayılır. Apriori önce sık tekli ürünleri, ardından yalnızca bu ürünlerden oluşan sık ikilileri bulur.
- En düşük destek %0,5 ve güven %30 olarak seçildi. Lift değeri 1 üzerinde olan kurallar güven ve ardından lift değerine göre sıralandı.
- Uygulamada başlangıç ürünü olarak en az bir kuralı bulunan ürünler seçilebilir. Test tüm ürünleri kapsar. Aralık 2011 verileri ayın ilk dokuz günüyle sınırlıdır.

## Yeniden üretim

Python 3.12 ile proje dizininde çalıştırılabilir. İlk çalıştırmada UCI arşivi indirilir.

~~~sh
python -m pip install -r requirements.txt
python -m unittest
python prepare.py
python analyze.py
python models.py
python build_site.py
~~~

[Kurallar](rules.csv) · [Test sonuçları](metrics.json) · [Analiz kodu](analyze.py)

## Kaynaklar

- Daqing Chen (2015), [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Tablo ve grafikler temizlenmiş veriden türetilmiştir.
- Caner Erden, Python ile Veri Madenciliği, Bölüm 12, Birliktelik Analizleri, s. 303–310.

