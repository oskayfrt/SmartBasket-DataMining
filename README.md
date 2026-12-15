# SmartBasket

Bir müşterinin sepetinde tek bir ürün gördüğümüzde, aynı faturadaki başka bir ürünü ilk üç öneri içinde bulabilir miyiz?

## İlk deneme

Önce Ornek.html dosyasını tarayıcıda aç. Dört yapay sepet üzerinden kahve ve filtre ilişkisini incele. Gerçek veri için aşağıdaki adımları tamamlayınca SmartBasket.html oluşur. Bir ürün seç ve ilk önerinin güven oranına bak. Ardından önerilen ürünü menüde bulabiliyorsan onu seç. Ters yöndeki oran neden değişiyor?

Dört sepet düşün. İçerikleri AB, AB, A ve C olsun. A ile B birlikte iki sepette görülür. Destek 2/4, A → B güveni 2/3, B → A güveni 2/2 olur. A → B için lift (2/3) / (2/4) ≈ 1,33 çıkar. Bu örnek test_basket.py içinde çalışır.

## Windows üzerinde yeniden üretme

Python 3.12 ile proje klasöründe PowerShell aç. İlk komut projeye özel bir Python ortamı oluşturur.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest
.\.venv\Scripts\python.exe prepare.py
.\.venv\Scripts\python.exe analyze.py
.\.venv\Scripts\python.exe demo.py
~~~

1. **prepare.py** UCI arşivini indirir. İptalleri, pozitif olmayan fiyat ve miktarları, temel bilgileri eksik satırları eler. Beş rakam ve isteğe bağlı harflerden oluşan stok kodlarını tutar. Böylece kargo gibi özel kodları dışarıda bırakır. Bu seçim bazı gerçek ürünleri de eleyebilir. Her faturada bir stok kodunu bir kez sayar.
2. **analyze.py** 1 Ekim 2011 öncesindeki sepetlerden kuralları öğrenir. Apriori mantığıyla önce desteği %0,5 altındaki ürünleri eler, sonra kalan ürünlerin ikili kombinasyonlarını sayar. Destek en az %0,5, güven en az %30 ve lift 1’in üzerindeyse kuralı rules.csv dosyasına yazar. Bunlar başlangıç eşikleridir.
3. **demo.py** kuralları HTML dosyasına gömer. Sıralama önce güven, eşitlikte lift değerine göredir.

## Değerlendirme

1 Ekim 2011 ve sonrasındaki her benzersiz fatura-ürün çifti bir denemedir. Ürün için kural varsa öneri verilir. İlk üç öneriden herhangi biri aynı faturada varsa isabet sayılır. Tek ürünlü sepetlerde isabet mümkün değildir. Bu deney aynı alışverişteki ürünleri inceler, sonraki alışverişi tahmin etmez.

## Kaynaklar

- Daqing Chen (2015), [Online Retail](https://doi.org/10.24432/C5BW33), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Kural tablosu temizlenmiş veriden türetilmiştir.
- Caner Erden, Python ile Veri Madenciliği, Bölüm 12, Birliktelik Analizleri, s. 303–310.

