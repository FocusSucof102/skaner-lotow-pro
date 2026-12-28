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
    "węgry": "🇭🇺", "hungary": "🇭🇺", "austria": "🇦🇹", "szwajcaria": "🇨🇭", "switzerland": "🇨🇭", "czechy": "🇨🇿", "czechia": "🇨🇿", "czech republic": "🇨🇿", "romania": "🇷🇴", "croatia": "🇭🇷", "albania": "🇦🇱", "bulgaria": "🇧🇬", "ireland": "🇮🇪", "malta": "🇲🇹", "cyprus": "🇨🇾", "finland": "🇫🇮"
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
    "LTN": (55, 40, 110, [
        ("Kolejka Luton DART + Pociąg Thameslink (St Pancras / Farringdon / Blackfriars)", "35–45 min", "ok. 135 zł (2 str.)", "https://www.thameslinkrailway.com/destinations-and-offers/destinations/luton-airport"),
        ("Kolejka Luton DART + Pociąg EMR Express (London St Pancras)", "32 min", "ok. 150 zł (2 str.)", "https://www.eastmidlandsrailway.co.uk/luton-airport-express"),
        ("Autobus National Express A1 / A2 (Victoria / Paddington / Baker St)", "55–75 min", "ok. 110 zł (2 str.)", "https://www.nationalexpress.com/en/airports"),
        ("Autobus Green Line 757 (London Victoria)", "75 min", "ok. 115 zł (2 str.)", "https://www.greenline.co.uk/timetables/757")
    ]),
    "STN": (55, 50, 125, [
        ("Pociąg Stansted Express (London Liverpool Street / Tottenham Hale)", "47 min", "ok. 190 zł (2 str.)", "https://www.stanstedexpress.com/"),
        ("Autobus National Express A6 / A7 / A8 / A9 (Victoria / Liverpool St / Stratford)", "60–90 min", "ok. 130 zł (2 str.)", "https://www.nationalexpress.com/en/airports"),
        ("Autobus Flibco / Airport Bus Express (Stratford / Liverpool Street)", "55–75 min", "ok. 125 zł (2 str.)", "https://www.flibco.com/en")
    ]),
    "LGW": (45, 35, 110, [
        ("Pociąg Thameslink / Southern (London Bridge / St Pancras / Victoria)", "30–40 min", "ok. 110 zł (2 str.)", "https://www.thameslinkrailway.com/destinations-and-offers/destinations/luton-airport"),
        ("Pociąg ekspresowy Gatwick Express (London Victoria)", "30 min", "ok. 195 zł (2 str.)", "https://www.gatwickexpress.com/"),
        ("Autobus National Express A3 (London Victoria)", "80 min", "ok. 100 zł (2 str.)", "https://www.nationalexpress.com/en/airports")
    ]),
    "MAN": (14, 20, 45, [
        ("Pociąg TransPennine Express / Northern (Manchester Piccadilly)", "15–20 min", "ok. 45 zł (2 str.)", "https://tpexpress.co.uk"),
        ("Tramwaj miejski Metrolink (Linia Navy do centrum)", "35 min", "ok. 45 zł (2 str.)", "https://tfgm.com"),
        ("Autobus miejski Stagecoach 43 / 103 (całodobowy do centrum)", "45 min", "ok. 22 zł (2 str.)", "https://stagecoachbus.com")
    ]),
    "BVA": (85, 80, 140, [
        ("Autobus Aerobus / Terravision (do Porte Maillot / La Défense)", "75–90 min", "ok. 140 zł (2 str.)", "https://www.aerobus.fr/en/"),
        ("Autobus miejski + Pociąg TER z dworca Beauvais (Gare du Nord)", "95 min", "ok. 150 zł (2 str.)", "https://www.sncf-connect.com/en-en/")
    ]),
    "DUB": (12, 30, 65, [("Autobus Dublin Express / Aircoach do centrum", "30 min", "ok. 65 zł (2 str.)", "https://dublinexpress.ie")]),
    "EIN": (8, 20, 40, [("Autobus miejski Bravo 400 / 401 do Eindhoven Centraal", "20 min", "ok. 40 zł (2 str.)", "https://9292.nl")]),
    "TRF": (110, 105, 220, [("Autobus Torp Ekspressen / Pociąg Vy do Oslo S", "105 min", "ok. 220 zł (2 str.)", "https://torpekspressen.no")]),
    "OSL": (47, 20, 100, [("Pociąg regionalny Vy / Flytoget do Oslo S", "20–23 min", "ok. 100 zł (2 str.)", "https://vy.no")]),
    "ATH": (33, 40, 75, [("Metro Linia 3 (Niebieska) / Autobus X95 do Syntagma", "40–55 min", "ok. 75 zł (2 str.)", "https://stasy.gr")]),
    "LCA": (8, 15, 25, [("Autobus miejski 425 do centrum Larnaki", "15 min", "ok. 25 zł (2 str.)", "https://publictransport.com.cy")]),
    "CTA": (6, 15, 20, [("Autobus ALIBUS do Catania Centrale / Piazza Stesicoro", "15 min", "ok. 20 zł (2 str.)", "https://amts.ct.it")]),
    "BGY": (45, 50, 90, [
        ("Autobus Terravision / Flibco (do Milano Centrale)", "50 min", "ok. 90 zł (2 str.)", "https://www.terravision.eu/airport_transfer/bus-bergamo-airport-milan/"),
        ("Autobus ATB 1 (do stacji Bergamo) + Pociąg Trenord", "65 min", "ok. 65 zł (2 str.)", "https://www.trenord.it/en/")
    ]),
    "CIA": (15, 40, 55, [
        ("Autobus SIT / Terravision (do Roma Termini)", "40 min", "ok. 55 zł (2 str.)", "https://www.sitbusshuttle.com/en/"),
        ("Autobus miejski ATAC 520 + Metro A", "45 min", "ok. 26 zł (2 str.)", "https://www.atac.roma.it/en/tickets-and-passes")
    ]),
    "FCO": (32, 32, 65, [
        ("Autobus TAM / SIT (do Roma Termini)", "45 min", "ok. 65 zł (2 str.)", "https://www.tambus.it/en/"),
        ("Pociąg ekspresowy Leonardo Express", "32 min", "ok. 120 zł (2 str.)", "https://www.trenitalia.com/en/services/leonardo-express.html")
    ]),
    "BCN": (14, 30, 26, [
        ("Metro L9 Sud (z przesiadką na L1/L3/L5 do centrum)", "35 min", "ok. 48 zł (2 str.)", "https://www.tmb.cat/en/barcelona/operating-hours-metro-bus"),
        ("Autobus ekspresowy Aerobús A1/A2 (Plaça Catalunya)", "30 min", "ok. 55 zł (2 str.)", "https://aerobusbarcelona.es/?lang=en"),
        ("Pociąg podmiejski Rodalies R2 Nord (z Terminala T2 do Passeig de Gràcia) + autobus R2", "26 min", "ok. 26 zł (2 str.)", "https://rodalies.gencat.cat/en/horaris/")
    ]),
    "MAD": (16, 30, 45, [
        ("Metro Linia 8 (do Nuevos Ministerios)", "25–30 min", "ok. 45 zł (2 str.)", "https://www.metromadrid.es/en/travel-in-the-metro/network-map"),
        ("Pociąg podmiejski Cercanías C1 / C10 (Atocha / Chamartín)", "25 min", "ok. 25 zł (2 str.)", "https://www.renfe.com/es/en/suburban/suburban-madrid"),
        ("Autobus ekspresowy Línea Exprés 203 (24h do Atocha / Cibeles)", "40 min", "ok. 45 zł (2 str.)", "https://www.emtmadrid.es/Home?lang=en-GB")
    ]),
    "LIS": (7, 20, 18, [
        ("Metro Lizbona (Linia Czerwona bezpośrednio z terminala)", "20 min", "ok. 18 zł (2 str.)", "https://www.metrolisboa.pt/en/plan-your-journey/"),
        ("Autobusy miejskie Carris 705 / 722 / 744 / 783", "30 min", "ok. 18 zł (2 str.)", "https://www.carris.pt/en/travel/")
    ]),
    "ALC": (9, 20, 35, [("Autobus miejski C-6 (co 20 min do centrum i dworca Renfe)", "20 min", "ok. 35 zł (2 str.)", "https://vectalia.es"), ("Taxi / Cabify do centrum Alicante", "15 min", "ok. 180 zł (2 str.)", "https://cabify.com")]),
    "AGP": (8, 12, 20, [("Pociąg podmiejski Renfe Cercanías C1 (co 20 min do Málaga Centro)", "12 min", "ok. 20 zł (2 str.)", "https://www.renfe.com/es/en/suburban/suburban-madrid"), ("Autobus ekspresowy Línea A Express (do Paseo del Parque)", "20 min", "ok. 35 zł (2 str.)", "https://emtmalaga.es")]),
    "MLA": (8, 25, 20, [("Autobus ekspresowy TD2 / TD3 / X4 do Valletty i Sliemy", "25 min", "ok. 20 zł (2 str.)", "https://www.publictransport.com.mt/en/routes-timetables"), ("Bolt / eCabs (szybki przejazd z terminala)", "15 min", "ok. 110 zł (2 str.)", "https://bolt.eu")]),
    "NAP": (7, 15, 45, [("Autobus ekspresowy Alibus (Stazione Centrale / Port)", "15 min", "ok. 45 zł (2 str.)", "https://www.anm.it/index.php?option=com_content&task=view&id=1314")])
}

# Rozdzielone połączenia kolejowe i autobusowe z Wrocławia (każdy przewoźnik osobno z własnym rozkładem i GPS)
TRASY_LADOWE_WRO = [
    ("Drezno (DE) — Autobus", "🇩🇪", 3.8, 215, "FlixBus bezp. (Wrocław MDA -> Dresden Hbf Bayrische Str.)", "https://flixbus.pl", "Dresden Hbf", "DE", "06:40 ➔ 10:25 lub 09:15 ➔ 13:00 (FlixBus bezp.)", "16:45 ➔ 20:30 lub 18:30 ➔ 22:15 (FlixBus bezp.)", "Dworzec Wrocław MDA (Wroclavia, poziom -2) • Stanowiska 1–6"),
    ("Drezno (DE) — Pociąg", "🇩🇪", 3.4, 215, "KD D99 + Trilex RE1 (Wrocław Gł. -> Zgorzelec -> Dresden Hbf)", "https://kolejedolnoslaskie.pl", "Dresden Hbf", "DE", "06:45 ➔ 10:08 lub 14:45 ➔ 18:08 (KD D99 / RE1)", "17:50 ➔ 21:15 (RE1 / KD D99)", "Wrocław Główny • Peron I / II (tory 1–4) • <a href='https://portalpasazera.pl' target='_blank'>Tablica PKP ↗</a>"),
    ("Praga (CZ) — Autobus", "🇨🇿", 4.5, 210, "FlixBus bezp. (Wrocław MDA -> Praha Florenc)", "https://flixbus.pl", "Praha Florenc", "CZ", "06:00 ➔ 10:40 lub 06:50 ➔ 11:10 (FlixBus bezp.)", "15:00 ➔ 19:20 lub 17:30 ➔ 22:00 (FlixBus bezp.)", "Dworzec Wrocław MDA (Wroclavia, poziom -2) • Stanowiska 1–6"),
    ("Praga (CZ) — Pociąg", "🇨🇿", 4.5, 245, "KD D26 + ČD Ex (Wrocław Gł. -> Lichkov -> Praha hl.n.)", "https://kolejedolnoslaskie.pl", "Praha hl.n.", "CZ", "06:18 ➔ 10:48 lub 14:18 ➔ 18:48 (KD D26 / ČD Ex)", "17:12 ➔ 21:42 (ČD Ex / KD D26)", "Wrocław Główny • Peron II / III (tory 3–6) • <a href='https://portalpasazera.pl' target='_blank'>Tablica PKP ↗</a>"),
    ("Berlin (DE) — Autobus", "🇩🇪", 4.3, 225, "FlixBus bezp. (Wrocław MDA -> Berlin ZOB / BER)", "https://flixbus.pl", "Berlin ZOB", "DE", "07:30 ➔ 11:50 lub 10:00 ➔ 14:20 (FlixBus bezp.)", "17:30 ➔ 21:50 (FlixBus bezp.)", "Dworzec Wrocław MDA (Wroclavia, poziom -2) • Stanowiska 1–6"),
    ("Berlin (DE) — Pociąg", "🇩🇪", 4.0, 285, "PKP Intercity EC 57 / EC 59 Wawel (Wrocław Gł. -> Berlin Hbf)", "https://intercity.pl", "Berlin Hbf", "DE", "07:10 ➔ 11:12 (EC 57 Wawel) / 15:10 ➔ 19:12 (EC 59)", "16:48 ➔ 20:50 (EC 56 Wawel)", "Wrocław Główny • Peron II / III (tory 3–6) • <a href='https://portalpasazera.pl' target='_blank'>Tablica PKP ↗</a>"),
    ("Wiedeń (AT) — Autobus", "🇦🇹", 8.2, 345, "FlixBus (Wrocław MDA -> Wien Erdberg VIB, 1 przesiadka / powrót bezp.)", "https://flixbus.pl", "Wien Erdberg", "AT", "06:50 ➔ 16:30 (9h40m, 1 przes.) lub 09:30 ➔ 19:15", "09:45 ➔ 16:30 (6h45m bezp.) lub 15:30 ➔ 00:55 (+1d)", "Dworzec Wrocław MDA (Wroclavia, poziom -2) • Stanowiska 1–6"),
    ("Wiedeń (AT) — Pociąg", "🇦🇹", 5.5, 330, "PKP Intercity IC 107 Sobieski / EC 105 (Wrocław Gł. -> Wien Hbf)", "https://intercity.pl", "Wien Hbf", "AT", "06:25 ➔ 11:55 (IC 107 / EC 105)", "16:10 ➔ 21:40 (EC 104 / IC 106)", "Wrocław Główny • Peron III / IV (tory 5–8) • <a href='https://portalpasazera.pl' target='_blank'>Tablica PKP ↗</a>"),
    ("Budapeszt (HU) — Pociąg", "🇭🇺", 7.5, 380, "PKP Intercity EC 131 Bathory (Wrocław Gł. -> Budapest-Nyugati)", "https://intercity.pl", "Budapest-Nyugati", "HU", "06:25 ➔ 13:55 (EC 131 Bathory)", "14:05 ➔ 21:40 (EC 130 Bathory)", "Wrocław Główny • Peron III / IV (tory 5–8) • <a href='https://portalpasazera.pl' target='_blank'>Tablica PKP ↗</a>")
]

def logo_przewoznika(linia, cel=""):
    """Dokumentacja funkcji logo_przewoznika."""
    s = (str(linia) + " " + str(cel)).lower()
    if "flixbus" in s:
        svg = "<svg width='32' height='22' viewBox='0 0 32 22' style='border-radius:4px'><rect width='32' height='22' fill='#73d700'/><text x='16' y='10' font-size='7.5' font-weight='900' fill='#fff' text-anchor='middle' font-family='sans-serif'>FLIX</text><text x='16' y='18.5' font-size='7.5' font-weight='900' fill='#fff' text-anchor='middle' font-family='sans-serif'>BUS</text></svg>"
        ico = "🚌"
    elif "koleje dolnośląskie" in s:
        svg = "<svg width='34' height='22' viewBox='0 0 34 22' style='border-radius:4px;border:1px solid #cbd5e1'><rect width='34' height='22' fill='#ffffff'/><text x='12' y='15' font-size='11' font-weight='900' fill='#111' text-anchor='middle' font-family='sans-serif'>KD</text><path d='M21 7 Q31 11 21 15' stroke='#e11d48' stroke-width='2.2' fill='none'/></svg>"
        ico = "🚆"
    elif "regiojet" in s:
        svg = "<svg width='32' height='22' viewBox='0 0 32 22' style='border-radius:4px'><rect width='32' height='22' fill='#ffcc00'/><text x='16' y='15' font-size='10' font-weight='900' fill='#111' text-anchor='middle' font-family='sans-serif'>RJ</text></svg>"
        ico = "🚌"
    elif "intercity" in s or "pkp" in s:
        svg = "<svg width='32' height='22' viewBox='0 0 32 22' style='border-radius:4px'><rect width='32' height='22' fill='#003399'/><text x='16' y='15' font-size='9.5' font-weight='900' fill='#ff8c00' text-anchor='middle' font-family='sans-serif'>PKP</text></svg>"
        ico = "🚆"
    elif "české" in s or "pociąg" in s:
        svg = "<svg width='32' height='22' viewBox='0 0 32 22' style='border-radius:4px'><rect width='32' height='22' fill='#008bd2'/><text x='16' y='15' font-size='10' font-weight='900' fill='#fff' text-anchor='middle' font-family='sans-serif'>ČD</text></svg>"
        ico = "🚆"
    elif "bus" in s or "autobus" in s:
        svg = "<svg width='32' height='22' viewBox='0 0 32 22' style='border-radius:4px'><rect width='32' height='22' fill='#2ea043'/><text x='16' y='15' font-size='9' font-weight='900' fill='#fff' text-anchor='middle' font-family='sans-serif'>BUS</text></svg>"
        ico = "🚌"
    elif "ryanair" in s:
        svg = "<svg width='32' height='22' viewBox='0 0 32 22' style='border-radius:4px'><rect width='32' height='22' fill='#073590'/><text x='16' y='15' font-size='10' font-weight='900' fill='#f1c933' text-anchor='middle' font-family='sans-serif'>FR</text></svg>"
        ico = "✈️"
    elif "wizz" in s:
        svg = "<svg width='32' height='22' viewBox='0 0 32 22' style='border-radius:4px'><rect width='32' height='22' fill='#c6007e'/><text x='16' y='15' font-size='10' font-weight='900' fill='#fff' text-anchor='middle' font-family='sans-serif'>W6</text></svg>"
        ico = "✈️"
    else:
        svg = "<svg width='32' height='22' viewBox='0 0 32 22' style='border-radius:4px'><rect width='32' height='22' fill='#1f6feb'/><text x='16' y='15' font-size='9.5' font-weight='900' fill='#fff' text-anchor='middle' font-family='sans-serif'>AIR</text></svg>"
        ico = "✈️"
    return f"<span style='display:inline-flex;align-items:center;gap:5px;vertical-align:middle'>{svg}<span style='font-size:1.25rem;line-height:1'>{ico}</span></span>"


NOCLEG_ZA_NOC_PLN = {
    "STN": 480, "LTN": 480, "LGW": 480, "LHR": 510, "MAN": 360, "DUB": 470,
    "BVA": 450, "ORY": 460, "CDG": 460, "NCE": 410, "OSL": 460, "TRF": 460,
    "EIN": 390, "AMS": 490, "BGY": 340, "CIA": 350, "FCO": 350, "NAP": 280,
    "CTA": 260, "BRI": 260, "BCN": 360, "MAD": 340, "ALC": 280, "AGP": 290,
    "LIS": 320, "MLA": 270, "ATH": 270, "LCA": 270, "PRG": 270, "VIE": 340, "BER": 330
}

CENTRUM_NOCLEG_MAP = {
    "BVA": "Paris City Centre", "ORY": "Paris City Centre", "CDG": "Paris City Centre",
    "STN": "Central London", "LTN": "Central London", "LGW": "Central London", "LHR": "Central London",
    "BGY": "Milan City Centre", "CIA": "Rome City Centre", "FCO": "Rome City Centre",
    "BCN": "Barcelona City Centre", "MAD": "Madrid City Centre", "TRF": "Oslo City Centre",
    "Wien Erdberg": "Wien Innere Stadt", "Berlin ZOB": "Berlin Mitte"
}

def szacuj_nocleg(kod_lub_miasto, kraj, wylot, powrot, tryb_typ):
    """Szuka noclegow wylacznie w centrum miasta (max 3 km od centrum), omijajac lotniska i obrzeza."""
    import urllib.parse
    from datetime import date
    if tryb_typ == "CB":
        return 0, 0, ""
    noce = max(1, (date.fromisoformat(powrot) - date.fromisoformat(wylot)).days)
    kl = str(kod_lub_miasto or "").strip()
    stawka = NOCLEG_ZA_NOC_PLN.get(kl.upper(), 210)
    raw = str(kraj or kl).split("—")[0].strip()
    if len(raw) > 4 and raw[3] == " " and raw[:3].isupper():
        raw = raw[4:].strip()
    cel_nocleg = CENTRUM_NOCLEG_MAP.get(kl.upper()) or CENTRUM_NOCLEG_MAP.get(kl) or f"{raw} City Centre"
    q = urllib.parse.quote(cel_nocleg)
    lk = ("https://www.booking." + f"com/searchresults.pl.html?ss={q}&checkin={wylot}&checkout={powrot}&group_adults=1&no_rooms=1&order=distance_from_search&nflt=distance%3D3000")
    return noce, noce * stawka, lk

POGODA_MIESIAC = {
    "ES": (13,14,17,20,23,28,31,31,27,22,17,14), "PT": (15,16,18,20,22,25,28,28,26,22,18,15),
    "IT": (11,12,15,19,24,28,31,31,26,21,16,12), "GR": (13,14,16,20,25,30,33,33,29,24,19,15),
    "MT": (16,16,17,20,24,28,31,32,29,25,21,17), "CY": (17,17,19,23,27,31,34,34,32,28,23,19),
    "FR": (8,9,13,16,20,23,26,26,22,17,11,8),   "GB": (8,8,11,14,17,20,23,22,19,15,11,8),
    "IE": (8,8,10,12,15,18,20,19,17,14,10,8),   "NL": (6,7,10,14,18,21,23,22,19,15,10,7),
    "BE": (6,7,11,15,19,21,23,23,19,15,10,7),   "DE": (3,5,9,14,19,22,24,24,19,14,8,4),
    "CZ": (2,4,9,14,19,22,24,24,19,13,7,3),    "AT": (3,5,10,15,20,23,26,25,20,14,8,4),
    "HU": (3,5,11,17,22,25,27,27,22,16,9,4),    "NO": (-2,-1,3,7,13,17,19,18,13,8,3,-1),
    "SE": (-2,-1,2,7,13,17,20,19,14,8,3,0),    "DK": (3,3,6,11,16,20,22,21,17,12,7,4)
}
KOD_KRAJ_LOT = {"ALC":"ES","AGP":"ES","BCN":"ES","MAD":"ES","PMI":"ES","TFS":"ES","LIS":"PT","OPO":"PT","BGY":"IT","CIA":"IT","FCO":"IT","NAP":"IT","CTA":"IT","BRI":"IT","ATH":"GR","MLA":"MT","LCA":"CY","BVA":"FR","ORY":"FR","CDG":"FR","NCE":"FR","STN":"GB","LTN":"GB","LGW":"GB","LHR":"GB","MAN":"GB","DUB":"IE","EIN":"NL","AMS":"NL","CRL":"BE","BER":"DE","DRS":"DE","PRG":"CZ","VIE":"AT","BUD":"HU","OSL":"NO","TRF":"NO","NYO":"SE","CPH":"DK"}

COORDS_MIAST = {
    "ALC":(38.35,-0.49),"AGP":(36.72,-4.42),"BCN":(41.39,2.17),"MAD":(40.42,-3.70),"PMI":(39.57,2.65),"TFS":(28.04,-16.57),
    "LIS":(38.72,-9.14),"OPO":(41.15,-8.61),"BGY":(45.46,9.19),"CIA":(41.90,12.50),"FCO":(41.90,12.50),"NAP":(40.85,14.27),
    "CTA":(37.50,15.09),"BRI":(41.12,16.87),"ATH":(37.98,23.73),"MLA":(35.90,14.51),"LCA":(34.92,33.62),"BVA":(48.86,2.35),
    "ORY":(48.86,2.35),"CDG":(48.86,2.35),"NCE":(43.71,7.26),"STN":(51.51,-0.13),"LTN":(51.51,-0.13),"LGW":(51.51,-0.13),
    "LHR":(51.51,-0.13),"MAN":(53.48,-2.24),"DUB":(53.35,-6.26),"EIN":(51.44,5.47),"AMS":(52.37,4.90),"CRL":(50.85,4.35),
    "BER":(52.52,13.40),"DRS":(51.05,13.74),"PRG":(50.08,14.44),"VIE":(48.21,16.37),"BUD":(47.50,19.04),"OSL":(59.91,10.75),
    "TRF":(59.91,10.75),"NYO":(59.33,18.07),"CPH":(55.68,12.57)
}
_METEO_CACHE = {}

def szacuj_pogode(kod_lub_cel, wylot, powrot=None):
    """Dokumentacja funkcji szacuj_pogode."""
    import requests
    from datetime import date
    k = str(kod_lub_cel or "").strip().upper()
    pw = str(powrot or wylot)
    ck = f"{k}_{wylot}_{pw}"
    if ck in _METEO_CACHE:
        return _METEO_CACHE[ck]
    kr = KOD_KRAJ_LOT.get(k) or ("CZ" if "PRAG" in k else ("DE" if any(x in k for x in ("BERLIN","DREZN")) else ("AT" if "WIED" in k else ("HU" if "BUDAP" in k else "IT"))))
    lat_lon = COORDS_MIAST.get(k) or {"CZ":(50.08,14.44),"DE":(52.52,13.40),"AT":(48.21,16.37),"HU":(47.50,19.04)}.get(kr)
    dni_do = (date.fromisoformat(str(wylot)) - date.today()).days
    if lat_lon and 0 <= dni_do <= 15:
        try:
            u = "https://api.open-meteo." + f"com/v1/forecast?latitude={lat_lon[0]}&longitude={lat_lon[1]}&daily=temperature_2m_max,precipitation_sum,snowfall_sum&timezone=auto&start_date={wylot}&end_date={pw}"
            d = requests.get(u, timeout=4).json().get("daily", {})
            tmax = max(d.get("temperature_2m_max") or (12,))
            rain = sum(d.get("precipitation_sum") or (0,))
            snow = sum(d.get("snowfall_sum") or (0,))
            if snow >= 0.5:
                res = f"❄️ ~{int(round(tmax))}°C (śnieg {snow:.1f}cm!)"
            elif rain >= 2.0:
                res = f"🌧️ ~{int(round(tmax))}°C (deszcz {rain:.1f}mm)"
            else:
                ico = "☀️" if tmax >= 23 else "🌤️"
                res = f"{ico} ~{int(round(tmax))}°C (bez opadów)"
            _METEO_CACHE[ck] = res
            return res
        except Exception:
            pass
    m = max(1, min(12, int(str(wylot)[5:7]))) - 1
    t = POGODA_MIESIAC.get(kr, (12,)*12)[m]
    deszcz_kr = {"GB":"częste przelotne opady","IE":"częste opady","NL":"możliwy deszcz","BE":"możliwy deszcz","NO":"możliwy śnieg/deszcz" if t<5 else "zmienna aura","SE":"możliwy śnieg" if t<4 else "pogodnie","ES":"sucho i słonecznie","PT":"sucho","GR":"sucho","MT":"sucho","CY":"sucho"}
    uwaga = deszcz_kr.get(kr, "możliwy śnieg" if t <= 2 else ("umiarkowane opady" if m in (3,4,9,10) else "przeważnie sucho"))
    ico = "☀️" if t >= 24 else ("🌤️" if t >= 17 else ("⛅" if t >= 10 else "🧥"))
    res = f"{ico} ~{t}°C ({uwaga})"
    _METEO_CACHE[ck] = res
    return res

FLIXBUS_UUID = {
    "WRO": ("40de69f1-8646-11e6-9066-549f350fcb0c", "Wroclaw"),
    "PRAG": ("40de1ad1-8646-11e6-9066-549f350fcb0c", "Praha"),
    "DREZN": ("40d901a5-8646-11e6-9066-549f350fcb0c", "Dresden"),
    "BERLIN": ("40d8f682-8646-11e6-9066-549f350fcb0c", "Berlin"),
    "WIED": ("40de5778-8646-11e6-9066-549f350fcb0c", "Wien"),
    "BUDAP": ("40de652d-8646-11e6-9066-549f350fcb0c", "Budapest"),
    "KTW": ("40de68e2-8646-11e6-9066-549f350fcb0c", "Katowice"),
    "POZ": ("40de6969-8646-11e6-9066-549f350fcb0c", "Poznan"),
    "KRK": ("40de6828-8646-11e6-9066-549f350fcb0c", "Krakow"),
    "WAW": ("40de66e5-8646-11e6-9066-549f350fcb0c", "Warszawa")
}
KOLEO_STACJE = {
    "PRAG": "praha-hlavni-nadrazi",
    "DREZN": "dresden-hauptbahnhof",
    "BERLIN": "berlin-hauptbahnhof",
    "WIED": "wien-hauptbahnhof",
    "BUDAP": "budapest-nyugati",
    "POZ": "poznan-glowny",
    "KRK": "krakow-glowny",
    "WAW": "warszawa-centralna"
}

def generuj_link_ladowy(cel_lub_kod, w, pw="", po_nocce=False):
    """Dokumentacja funkcji generuj_link_ladowy."""
    import urllib.parse
    s = str(cel_lub_kod or "").upper()
    kl = next((k for k in ("PRAG","DREZN","BERLIN","WIED","BUDAP","KTW","POZ","KRK","WAW") if k in s), "")
    if not kl:
        m_naz = str(cel_lub_kod or "").split("—")[0].split("(")[0].strip()
        mq = urllib.parse.quote(m_naz)
        if "AUTOBUS" in s or "FLIX" in s:
            return ("https://shop.flixbus." + f"pl/search?route=Wroclaw-{mq}&rideDate={d1}&backRideDate={d2}&adult=1&_locale=pl")
        return ("https://www.google." + f"com/maps/dir/?api=1&origin=Wroclaw+Glowny&destination={mq}&travelmode=transit")
    d1 = f"{w[8:10]}.{w[5:7]}.{w[0:4]}"
    d2 = f"{pw[8:10]}.{pw[5:7]}.{pw[0:4]}" if pw else d1
    if "AUTOBUS" in s or "FLIX" in s or "KTW" in s:
        dep_id, dep_naz = FLIXBUS_UUID["WRO"]
        arr_id, arr_naz = FLIXBUS_UUID.get(kl, FLIXBUS_UUID["PRAG"])
        route_q = urllib.parse.quote(f"{dep_naz}-{arr_naz}")
        return ("https://shop.flixbus." + f"pl/search?departureCity={dep_id}&arrivalCity={arr_id}&route={route_q}&rideDate={d1}&backRideDate={d2}&adult=1&_locale=pl")
    st_cel = KOLEO_STACJE.get(kl, "praha-hlavni-nadrazi")
    d1_k = f"{w[8:10]}-{w[5:7]}-{w[0:4]}"
    godz_start = "16:00" if po_nocce else "06:00"
    return ("https://koleo." + f"pl/rozklad-pkp/wroclaw-glowny/{st_cel}/{d1_k}_{godz_start}/all/all")
