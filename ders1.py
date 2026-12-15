"""Sepetlerde bir ürünü saymayı öğrenelim."""
sepetler = [
    {"Kahve", "Filtre"},
    {"Kahve", "Filtre"},
    {"Kahve"},
    {"Çay"},
]


def guven(urun, oneri):
    toplam = 0
    birlikte = 0
    for sepet in sepetler:
        if urun in sepet:
            toplam += 1
            if oneri in sepet:
                birlikte += 1
    if toplam == 0:
        return "Bu ürün hiç alınmamış."
    return f"{birlikte}/{toplam} = %{100 * birlikte / toplam:.2f}"


if __name__ == "__main__":
    for sira, sepet in enumerate(sepetler, 1):
        print(sira, ", ".join(sorted(sepet)))
    print("Kahve -> Filtre:", guven("Kahve", "Filtre"))
    print("Filtre -> Kahve:", guven("Filtre", "Kahve"))
