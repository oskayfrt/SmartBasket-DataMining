# SmartBasket

UCI Online Retail verilerinde birlikte satın alınan ürünleri bulan, ürün araması ve aylık sepet grafiği içeren çevrimdışı öneri uygulaması.

**[Uygulamayı indir](https://raw.githubusercontent.com/oskayfrt/SmartBasket-DataMining/main/SmartBasket.html)** ve dosyayı tarayıcıda aç. Python kurulumu gerekmez. Arama alanına 22386 yazıldığında pembe puantiyeli çantayla birlikte alınan ürünler görünür.

## Bulgular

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
python demo.py
~~~

[Kurallar](rules.csv) · [Test sonuçları](metrics.json) · [Analiz kodu](analyze.py)

## Kaynaklar

- Daqing Chen (2015), [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Tablo ve grafikler temizlenmiş veriden türetilmiştir.
- Caner Erden, Python ile Veri Madenciliği, Bölüm 12, Birliktelik Analizleri, s. 303–310.
