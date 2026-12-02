import random


LOGO_BATKOMPUTERA = r"""
       _==/          i     i          \==_
     /XX/            |\___/|            \XX\
   /XXXX\            |XXXXX|            /XXXX\
  |XXXXXX\_         _XXXXXXX_         _/XXXXXX|
 XXXXXXXXXXXxxxxxxxXXXXXXXXXXXxxxxxxxXXXXXXXXXXX
|XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX|
XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
|XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX|
 XXXXXX/^^^^^\XXXXXXXXXXXXXXXXXXXXX/^^^^^\XXXXXX
  |XXX|       \XXX/^^\XXXXX/^^\XXX/       |XXX|
    \XX\       \X/    \XXX/    \X/       /XX/
       "\       "      \X/      "       /"
"""

PROTOKOLY = ["TCP", "UDP", "ICMP", "SSH"]
PORTY_DOCELOWE = [22, 80, 443, 3389, 8080]

# Zagnieżdżony słownik z regułami (Dzień 9)
POLITYKA_FIREWALLA = {
    "zablokowane_porty": [3389, 8080],
    "maks_bezpieczny_rozmiar": 1500,
    "punkty_zagrozenia": {
        "zablokowany_port": 40,
        "za_duzy_pakiet": 30,
        "podejrzane_ssh": 50
    }
}


def sprawdz_pakiet(pakiet, polityka, dziennik_zagrozen ):
    poziom_zagrozenia = 0
    powody = []
    if pakiet["port"] in polityka["zablokowane_porty"]:
        poziom_zagrozenia += polityka["punkty_zagrozenia"]["zablokowany_port"]
        powody.append("Zablokowany port")

    if pakiet["rozmiar"] > polityka["maks_bezpieczny_rozmiar"]:
        poziom_zagrozenia += polityka["punkty_zagrozenia"]["za_duzy_pakiet"]
        powody.append("Za duży pakiet")

    if pakiet["protokol"] == "SSH" and pakiet["port"] != 22:
        poziom_zagrozenia += polityka["punkty_zagrozenia"]["podejrzane_ssh"]
        powody.append("Podejrzany tunel SSH")

    print(
        f"[PKT] {pakiet['zrodlowe_ip']}:{pakiet['port']} ({pakiet['protokol']}, {pakiet['rozmiar']}B) -> Zagrożenie: {poziom_zagrozenia}")

    if poziom_zagrozenia > 0:
        dziennik_zagrozen[pakiet["zrodlowe_ip"]] = poziom_zagrozenia
        print(f"   >>> ZABLOKOWANO! Powody: {powody}")

def znajdz_glownego_atakujacego(dziennik_zagrozen):
    if len(dziennik_zagrozen) == 0:
        print("\n[STATUS] Perymetr bezpieczny. Zero wykrytych włamań.")
    else:
        najgrozniejsze_ip = ""
        maks_punkty = 0

        for ip in dziennik_zagrozen:
            punkty = dziennik_zagrozen[ip]
            if punkty > maks_punkty:
                maks_punkty = punkty
                najgrozniejsze_ip = ip

        print(f"\n[ALARM] Wykryto {len(dziennik_zagrozen)} podejrzanych adresów IP")
        print(f"[ALARM] Najgroźniejszy atakujący: {najgrozniejsze_ip} (Wynik zagrożenia: {maks_punkty})")


print(LOGO_BATKOMPUTERA)
skanowanie_aktywne = True

while skanowanie_aktywne:
    print("\n=== [BATKOMPUTER]: NOWA FALA SKANOWANIA WAYNETECH ===")
    dziennik_zagrozen = {}

    liczba_pakietów=int(input("Ile pakietów chcesz przeskanować?"))
    for i in range(liczba_pakietów):
        nowy_pakiet = {
            "zrodlowe_ip": f"192.168.1.{random.randint(10, 250)}",
            "port": random.choice(PORTY_DOCELOWE),
            "protokol": random.choice(PROTOKOLY),
            "rozmiar": random.randint(64, 2500),
        }
        sprawdz_pakiet(nowy_pakiet, POLITYKA_FIREWALLA, dziennik_zagrozen)
    pass

    znajdz_glownego_atakujacego(dziennik_zagrozen)
    odpowiedz=input("Uruchomić kolejną falę skanowania? t/n")
    odpowiedz.lower()
    if odpowiedz != "t":
        skanowanie_aktywne = False
        print("[BATKOMPUTER]: Wyłączenie siatki obronnej")

    pass
