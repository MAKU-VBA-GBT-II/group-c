"""Dört üyeli ekip provasında kendi rolünü çekmeden kura oluşturur."""
from itertools import permutations
from secrets import choice

ROLLER = {
    "Rüveyda": "Ajan 2",
    "Hiranur": "Ajan 1",
    "Melih": "Çekirdek",
    "Gürol": "Ajan 3",
}
SORULAR = {
    "Ajan 1": "Bültenin kaynağı ve yayın saati nasıl doğrulanır?",
    "Ajan 2": "Dördüncü ek işlem 550.000 TL iken neden 600.000 TL eşik uygulanıyor?",
    "Çekirdek": "Kullanıcı izni reddederse veya adaptör yanıt vermezse ne olur?",
    "Ajan 3": "Eksik hesaplama denetimi, nihai raporun onayını nasıl etkiler?",
}


def secenekler():
    return [dict(zip(ROLLER, sira)) for sira in permutations(ROLLER.values())
            if all(rol != asil for rol, asil in zip(sira, ROLLER.values()))]


if __name__ == "__main__":
    print("Prova kurası · Bu çıktı katılım teyidi sayılmaz.")
    for kisi, rol in choice(secenekler()).items():
        print(f"{kisi} → {rol} · {SORULAR[rol]}")
