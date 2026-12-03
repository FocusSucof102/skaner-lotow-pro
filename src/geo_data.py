"""
Moduł: geo_data.py
Opis: Dane geograficzne i logistyczne. Zawiera odległości wszystkich lotnisk od Wrocławia,
      wbudowane wektorowe herby miast (SVG - działające offline bez błędów ładowania),
      flagi państw, koszty/czasy dojazdu z Wrocławia na inne lotniska oraz transfery do centrów miast.
"""

# Dystans w km od Wrocławia (WRO = 0 -> zawsze na górze tabel)
DYSTANS_OD_WRO = {
    "WRO": 0, "IEG": 145, "POZ": 146, "DRS": 170, "KTW": 170, "LCJ": 185,
    "PRG": 215, "OSR": 220, "KRK": 235, "BZG": 236, "BER": 280, "WMI": 300,
    "WAW": 301, "RDO": 305, "SZZ": 325, "VIE": 330, "GDN": 375, "RZE": 385,
    "LUZ": 410, "SZY": 420
}

LOTNISKA_LISTA = [
    ("WRO", "Wrocław"), ("KTW", "Katowice"), ("POZ", "Poznań"), ("KRK", "Kraków"),
    ("WAW", "Warszawa Chopina"), ("WMI", "Warszawa Modlin"), ("RDO", "Radom"),
    ("GDN", "Gdańsk"), ("SZZ", "Szczecin"), ("BZG", "Bydgoszcz"), ("LCJ", "Łódź"),
    ("LUZ", "Lublin"), ("RZE", "Rzeszów"), ("SZY", "Olsztyn-Mazury"), ("IEG", "Zielona Góra"),
    ("BER", "Berlin (DE)"), ("PRG", "Praga (CZ)"), ("VIE", "Wiedeń (AT)"), ("DRS", "Drezno (DE)")
]

def generuj_herb_svg(kod):
    """Generuje lekki, ostry herb miasta w formacie SVG dla danego lotniska (zero zapytań sieciowych)."""
    kolory = {
        "WRO": ("#d90429", "#ffd100", "W"),   # Czerwono-żółty herb Wrocławia
        "KTW": ("#00509d", "#ffd100", "K"),   # Niebiesko-złoty Katowic
        "POZ": ("#003566", "#ffffff", "P"),   # Granatowo-biały Poznania
        "KRK": ("#0077b6", "#ffffff", "KR"),  # Błękitno-biały Krakowa
        "WAW": ("#d90429", "#ffd100", "WA"),  # Czerwono-złoty Warszawy
        "WMI": ("#d90429", "#ffd100", "WM"),
        "GDN": ("#d90429", "#ffd100", "GD"),  # Czerwono-złoty Gdańska
        "BER": ("#ffffff", "#d90429", "BE"),  # Biało-czerwony Berlina
        "PRG": ("#d90429", "#ffd100", "PR"),  # Czerwono-złoty Pragi
        "VIE": ("#d90429", "#ffffff", "VI")   # Czerwono-biały Wiednia
    }
    c1, c2, lit = kolory.get(kod, ("#30363d", "#58a6ff", kod[:2]))
    return (
        f"<svg width='18' height='20' viewBox='0 0 18 20' style='vertical-align:middle;margin-right:5px'>"
        f"<path d='M1,1 H17 V11 C17,16 9,19 9,19 C9,19 1,16 1,11 Z' fill='{c1}' stroke='{c2}' stroke-width='1.5'/>"
        f"<text x='9' y='12' font-size='7.5' font-weight='bold' fill='{c2}' text-anchor='middle' font-family='sans-serif'>{lit}</text></svg>"
    )

FLAGI = {
    "włochy": "🇮🇹", "italy": "🇮🇹", "hiszpania": "🇪🇸", "spain": "🇪🇸",
    "wielka brytania": "🇬🇧", "united kingdom": "🇬🇧", "portugalia": "🇵🇹", "portugal": "🇵🇹",
    "grecja": "🇬🇷", "greece": "🇬🇷", "francja": "🇫🇷", "france": "🇫🇷",
    "niemcy": "🇩🇪", "germany": "🇩🇪", "holandia": "🇳🇱", "netherlands": "🇳🇱",
    "belgia": "🇧🇪", "belgium": "🇧🇪", "norwegia": "🇳🇴", "norway": "🇳🇴",
    "szwecja": "🇸🇪", "sweden": "🇸🇪", "dania": "🇩🇰", "denmark": "🇩🇰",
    "finlandia": "🇫🇮", "irlandia": "🇮🇪", "malta": "🇲🇹", "cypr": "🇨🇾",
    "chorwacja": "🇭🇷", "albania": "🇦🇱", "bułgaria": "🇧🇬", "rumunia": "🇷🇴",
    "węgry": "🇭🇺", "austria": "🇦🇹", "szwajcaria": "🇨🇭", "czechy": "🇨🇿"
}

# Dojazd z Wrocławia na lotnisko wylotu i powrót do WRO:
# (czas_w_1_strone_h, koszt_2_strony_PLN, opis_polaczenia, link_do_rozkladu)
DOJAZD_Z_WRO = {
    "WRO": (0.5, 10, "MPK Wrocław (autobus 106 / nocny 206 z Dworca Gł.)", "https://www.wroclaw.pl"),
    "POZ": (2.5, 110, "PKP Intercity (2h) + MPK Poznań (25 min)", "https://rozklad-pkp.pl"),
    "KTW": (2.5, 110, "FlixBus bezpośrednio pod terminal KTW (2h 30m)", "https://flixbus.pl"),
    "KRK": (3.5, 140, "PKP Intercity (3h) + Koleje Małopolskie (17 min)", "https://rozklad-pkp.pl"),
    "BER": (4.0, 170, "FlixBus bezpośrednio na lotnisko Berlin BER (4h)", "https://flixbus.pl"),
    "PRG": (4.5, 160, "FlixBus / Koleje Dolnośląskie + CD + Bus AE", "https://flixbus.pl"),
    "DRS": (3.5, 150, "Koleje Dolnośląskie (pociąg bezp. Wrocław - Drezno)", "https://kolejedolnoslaskie.pl"),
    "VIE": (5.0, 210, "PKP Intercity (bezp. do Wiednia) + S-Bahn S7", "https://rozklad-pkp.pl"),
    "WAW": (4.0, 180, "PKP Intercity (3h 40m) + SKM S2/S3 na lotnisko", "https://rozklad-pkp.pl"),
    "WMI": (4.5, 190, "PKP Intercity + Koleje Mazowieckie / FlixBus Modlin", "https://flixbus.pl")
}

# Transfer z lotniska docelowego do centrum miasta:
# (km, czas_1_str_min, najtanszy_koszt_2_str_PLN, lista_opcji_dojazdu)
TRANSFERY_MIASTA = {
    "BGY": (45, 50, 90, [
        ("Autobus Terravision / Flibco (do Milano Centrale)", "50 min", "ok. 90 zł (2 str.)", "https://terravision.eu"),
        ("Autobus ATB 1 (do stacji Bergamo) + Pociąg Trenord", "65 min", "ok. 65 zł (2 str.)", "https://trenord.it")
    ]),
    "CIA": (15, 40, 55, [
        ("Autobus SIT / Terravision (do Roma Termini)", "40 min", "ok. 55 zł (2 str.)", "https://sitbusshuttle.com"),
        ("Autobus miejski ATAC 520 + Metro A", "45 min", "ok. 26 zł (2 str.)", "https://atac.roma.it")
    ]),
    "FCO": (32, 32, 65, [
        ("Autobus TAM / SIT (do Roma Termini)", "45 min", "ok. 65 zł (2 str.)", "https://tambus.it"),
        ("Pociąg ekspresowy Leonardo Express", "32 min", "ok. 120 zł (2 str.)", "https://trenitalia.com")
    ]),
    "STN": (55, 50, 140, [
        ("Autobus National Express (do London Liverpool St / Victoria)", "60 min", "ok. 140 zł (2 str.)", "https://nationalexpress.com"),
        ("Pociąg Stansted Express", "47 min", "ok. 190 zł (2 str.)", "https://stanstedexpress.com")
    ]),
    "ALC": (9, 20, 35, [("Autobus miejski C-6 (co 20 min do centrum)", "20 min", "ok. 35 zł (2 str.)", "https://vectalia.es")]),
    "AGP": (8, 12, 20, [("Pociąg podmiejski Renfe Cercanías C1 (co 20 min)", "12 min", "ok. 20 zł (2 str.)", "https://renfe.com")]),
    "BCN": (14, 30, 50, [("Metro L9 Sud / Autobus Aerobús do centrum", "30 min", "ok. 50 zł (2 str.)", "https://aerobusbarcelona.es")]),
    "LIS": (7, 20, 20, [("Metro Lizbona (Linia Czerwona bezpośrednio z terminala)", "20 min", "ok. 20 zł (2 str.)", "https://metrolisboa.pt")]),
    "MLA": (8, 25, 20, [("Autobus ekspresowy TD2 / X4 do Valletty", "25 min", "ok. 20 zł (2 str.)", "https://publictransport.com.mt")]),
    "NAP": (7, 15, 45, [("Autobus ekspresowy Alibus (Stazione Centrale / Port)", "15 min", "ok. 45 zł (2 str.)", "https://anm.it")])
}

# Rozdzielone połączenia kolejowe i autobusowe z Wrocławia (każdy przewoźnik osobno z własnym rozkładem i GPS)
TRASY_LADOWE_WRO = [
    ("Praga (CZ) — Autobus", "🇨🇿", 4.2, 130, "FlixBus (bezpośrednio: Wrocław MDA ➔ Praha Florenc)", "https://flixbus.pl", "Wrocław Główny", "Praha ÚAN Florenc"),
    ("Praga (CZ) — Pociąg", "🇨🇿", 4.5, 150, "Koleje Dolnośląskie + České dráhy (przez Lichkov)", "https://cd.cz", "Wrocław Główny", "Praha hlavní nádraží"),
    ("Drezno (DE) — Pociąg", "🇩🇪", 3.5, 145, "Koleje Dolnośląskie (pociąg bezpośredni z Wrocławia Gł.)", "https://kolejedolnoslaskie.pl", "Wrocław Główny", "Dresden Hauptbahnhof"),
    ("Drezno (DE) — Autobus", "🇩🇪", 3.3, 120, "FlixBus (bezpośrednio: Wrocław MDA ➔ Dresden Hbf)", "https://flixbus.pl", "Wrocław Główny", "Dresden Hauptbahnhof"),
    ("Berlin (DE) — Pociąg", "🇩🇪", 4.0, 170, "PKP Intercity / DB (pociąg bezpośredni z Wrocławia Gł.)", "https://intercity.pl", "Wrocław Główny", "Berlin Hauptbahnhof"),
    ("Berlin (DE) — Autobus", "🇩🇪", 4.2, 130, "FlixBus (bezpośrednio: Wrocław MDA ➔ Berlin ZOB/Hbf)", "https://flixbus.pl", "Wrocław Główny", "Berlin Hauptbahnhof"),
    ("Wiedeń (AT) — Pociąg", "🇦🇹", 4.8, 190, "PKP Intercity / ÖBB (pociąg bezpośredni z Wrocławia Gł.)", "https://intercity.pl", "Wrocław Główny", "Wien Hauptbahnhof"),
    ("Wiedeń (AT) — Autobus", "🇦🇹", 5.2, 150, "FlixBus / RegioJet (Wrocław MDA ➔ Wien Erdberg)", "https://regiojet.pl", "Wrocław Główny", "Wien Hauptbahnhof")
]
