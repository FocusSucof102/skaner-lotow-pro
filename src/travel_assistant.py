"""
Moduł: travel_assistant.py
Opis: Pełne tłumaczenia całego interfejsu aplikacji (etykiety, przyciski, sekcje)
      oraz rozbudowany Asystent Trasy (Etapy 1-5) z niezależnym przełącznikiem języka
      i syntezatorem mowy Web Speech API.
"""

UI_TLUMACZENIA = {
    "pl": {
        "title": "Skaner Podróży Pro", "assist_btn": "🗣️ Asystent Trasy & Rozmówki (Etapy 1-5)",
        "lbl_air": "1. Lotniska wylotu (Wrocław pierwszy):", "p_wro": "Tylko Wrocław (WRO)",
        "p_near": "WRO + Berlin + Praga", "p_allpl": "Cała Polska (15)",
        "sum_air": "▼ Rozwiń pełną listę lotnisk", "lbl_time": "2. Zakres czasu:",
        "p_3m": "Najbliższe 3 mies.", "p_6m": "Najbliższe 6 mies.", "p_18m": "Cały horyzont (18m)",
        "sum_cal": "▼ Rozwiń kalendarz miesięcy", "lbl_mode": "Tryb wyjazdu",
        "lbl_dest": "Miasto / Państwo", "lbl_stops": "Przesiadki lot",
        "lbl_bus": "Pociągi i Autobusy z Wrocławia (PKP / FlixBus / KD)",
        "search": "🔍 Szukaj połączeń", "stop": "⏹ Przerwij"
    },
    "en": {
        "title": "Travel Scanner Pro", "assist_btn": "🗣️ Route Assistant & Phrasebook (Stages 1-5)",
        "lbl_air": "1. Departure airports (Wrocław first):", "p_wro": "Wrocław only (WRO)",
        "p_near": "WRO + Berlin + Prague", "p_allpl": "All Poland (15)",
        "sum_air": "▼ Expand full airport list", "lbl_time": "2. Time range:",
        "p_3m": "Next 3 months", "p_6m": "Next 6 months", "p_18m": "Full horizon (18m)",
        "sum_cal": "▼ Expand month calendar", "lbl_mode": "Trip type",
        "lbl_dest": "City / Country", "lbl_stops": "Flight stops",
        "lbl_bus": "Trains & Buses from Wrocław (PKP / FlixBus)",
        "search": "🔍 Search connections", "stop": "⏹ Stop"
    },
    "it": {
        "title": "Scanner Viaggi Pro", "assist_btn": "🗣️ Assistente di Viaggio & Frasario (Tappe 1-5)",
        "lbl_air": "1. Aeroporti di partenza:", "p_wro": "Solo Breslavia (WRO)",
        "p_near": "WRO + Berlino + Praga", "p_allpl": "Tutta la Polonia (15)",
        "sum_air": "▼ Elenco completo aeroporti", "lbl_time": "2. Intervallo di tempo:",
        "p_3m": "Prossimi 3 mesi", "p_6m": "Prossimi 6 mesi", "p_18m": "Tutto l'anno (18m)",
        "sum_cal": "▼ Calendario mesi", "lbl_mode": "Tipo di viaggio",
        "lbl_dest": "Città / Paese", "lbl_stops": "Scali volo",
        "lbl_bus": "Treni e Autobus da Breslavia",
        "search": "🔍 Cerca collegamenti", "stop": "⏹ Ferma"
    },
    "es": {
        "title": "Escáner de Viajes Pro", "assist_btn": "🗣️ Asistente de Ruta y Frases (Etapas 1-5)",
        "lbl_air": "1. Aeropuertos de salida:", "p_wro": "Solo Breslavia (WRO)",
        "p_near": "WRO + Berlín + Praga", "p_allpl": "Toda Polonia (15)",
        "sum_air": "▼ Lista completa de aeropuertos", "lbl_time": "2. Rango de tiempo:",
        "p_3m": "Próximos 3 meses", "p_6m": "Próximos 6 meses", "p_18m": "Todo el año (18m)",
        "sum_cal": "▼ Calendario de meses", "lbl_mode": "Tipo de viaje",
        "lbl_dest": "Ciudad / País", "lbl_stops": "Escalas",
        "lbl_bus": "Trenes y Autobuses desde Breslavia",
        "search": "🔍 Buscar conexiones", "stop": "⏹ Detener"
    },
    "de": {
        "title": "Reise-Scanner Pro", "assist_btn": "🗣️ Reiseassistent & Sprachführer (Etappen 1-5)",
        "lbl_air": "1. Abflughäfen (Breslau zuerst):", "p_wro": "Nur Breslau (WRO)",
        "p_near": "WRO + Berlin + Prag", "p_allpl": "Ganz Polen (15)",
        "sum_air": "▼ Alle Flughäfen anzeigen", "lbl_time": "2. Zeitraum:",
        "p_3m": "Nächste 3 Monate", "p_6m": "Nächste 6 Monate", "p_18m": "Gesamter Zeitraum (18M)",
        "sum_cal": "▼ Monatskalender öffnen", "lbl_mode": "Reiseart",
        "lbl_dest": "Stadt / Land", "lbl_stops": "Zwischenstopps",
        "lbl_bus": "Züge & Busse ab Breslau",
        "search": "🔍 Verbindungen suchen", "stop": "⏹ Stopp"
    }
}

ETAPY_ROZMOWKI = [
    ("Etap 1: Wyjście z domu, dworzec i dojazd na lotnisko", [
        ("Gdzie jest peron pociągu/autobusu na lotnisko?", {"en":("Where is the platform for the airport train/bus?","en-US"),"it":("Dov'è il binario per il treno/autobus per l'aeroporto?","it-IT"),"es":("¿Dónde está el andén del tren/autobús al aeropuerto?","es-ES"),"de":("Wo ist der Bahnsteig zum Flughafen?","de-DE")}),
        ("Czy ten pociąg/autobus jedzie bezpośrednio na terminal?", {"en":("Does this train/bus go directly to the terminal?","en-US"),"it":("Questo treno/autobus va direttamente al terminal?","it-IT"),"es":("¿Este tren/autobús va directo a la terminal?","es-ES"),"de":("Fährt dieser Zug/Bus direkt zum Terminal?","de-DE")}),
        ("Pociąg jest opóźniony. Jaki jest najszybszy alternatywny dojazd?", {"en":("The train is delayed. What is the fastest alternative?","en-US"),"it":("Il treno è in ritardo. Qual è l'alternativa più veloce?","it-IT"),"es":("El tren lleva retraso. ¿Cuál es la alternativa más rápida?","es-ES"),"de":("Der Zug hat Verspätung. Was ist die schnellste Alternative?","de-DE")})
    ]),
    ("Etap 2: Lotnisko, odprawa i bramka (Gate)", [
        ("Gdzie jest moja bramka (Gate) i kontrola bezpieczeństwa?", {"en":("Where is my boarding gate and security check?","en-US"),"it":("Dove si trova il mio gate e il controllo sicurezza?","it-IT"),"es":("¿Dónde está mi puerta de embarque y el control?","es-ES"),"de":("Wo ist mein Flugsteig (Gate) und die Sicherheitskontrolle?","de-DE")}),
        ("Mam tylko mały plecak. Czy mój lot jest o czasie?", {"en":("I only have a small backpack. Is my flight on time?","en-US"),"it":("Ho solo uno zaino piccolo. Il mio volo è in orario?","it-IT"),"es":("Solo llevo una mochila pequeña. ¿Mi vuelo está en hora?","es-ES"),"de":("Ich habe nur einen kleinen Rucksack. Ist mein Flug pünktlich?","de-DE")}),
        ("Mój lot się opóźnił i mam przesiadkę. Kto może mi pomóc?", {"en":("My flight is delayed and I have a connection. Who can help?","en-US"),"it":("Il mio volo è in ritardo e ho una coincidenza. Chi può aiutarmi?","it-IT"),"es":("Mi vuelo está retrasado y tengo conexión. ¿Quién puede ayudarme?","es-ES"),"de":("Mein Flug hat Verspätung und ich habe einen Anschlussflug.","de-DE")})
    ]),
    ("Etap 3: Przylot i transfer z lotniska do centrum", [
        ("Gdzie mogę kupić i skasować bilet do centrum miasta?", {"en":("Where can I buy and validate a ticket to the city center?","en-US"),"it":("Dove posso comprare e convalidare il biglietto per il centro?","it-IT"),"es":("¿Dónde puedo comprar y validar el billete al centro?","es-ES"),"de":("Wo kann ich ein Ticket ins Stadtzentrum kaufen und entwerten?","de-DE")}),
        ("Czy mogę zapłacić kartą zbliżeniową bezpośrednio w autobusie?", {"en":("Can I pay by contactless card directly on the bus?","en-US"),"it":("Posso pagare con carta contactless direttamente sull'autobus?","it-IT"),"es":("¿Puedo pagar con tarjeta sin contacto en el autobús?","es-ES"),"de":("Kann ich direkt im Bus kontaktlos mit Karte bezahlen?","de-DE")}),
        ("Na którym przystanku wysiąść, żeby dojść do centrum / dworca?", {"en":("Which stop should I get off at for the center / station?","en-US"),"it":("A quale fermata devo scendere per il centro / la stazione?","it-IT"),"es":("¿En qué parada debo bajar para el centro / la estación?","es-ES"),"de":("An welcher Haltestelle muss ich für das Zentrum aussteigen?","de-DE")})
    ])
]

ETAPY_ROZMOWKI.extend([
    ("Etap 4: Komunikacja miejska i hotel (Check-in / Check-out)", [
        ("Mam rezerwację na nazwisko Przybył. Czy mogę zostawić bagaż?", {"en":("I have a reservation under Przybył. Can I leave my bag?","en-US"),"it":("Ho una prenotazione a nome Przybył. Posso lasciare il bagaglio?","it-IT"),"es":("Tengo una reserva a nombre de Przybył. ¿Puedo dejar mi equipaje?","es-ES"),"de":("Ich habe eine Reservierung auf den Namen Przybył. Kann ich mein Gepäck lassen?","de-DE")}),
        ("O której godzinie jest wymeldowanie i jakie jest hasło do Wi-Fi?", {"en":("What time is check-out and what is the Wi-Fi password?","en-US"),"it":("A che ora è il check-out e qual è la password del Wi-Fi?","it-IT"),"es":("¿A qué hora es el check-out y cuál es la contraseña del Wi-Fi?","es-ES"),"de":("Wann ist Check-out und wie lautet das WLAN-Passwort?","de-DE")}),
        ("Gdzie jest najbliższy sklep spożywczy lub apteka?", {"en":("Where is the nearest grocery store or pharmacy?","en-US"),"it":("Dov'è il supermercato o la farmacia più vicina?","it-IT"),"es":("¿Dónde está el supermercado o la farmacia más cercana?","es-ES"),"de":("Wo ist der nächste Supermarkt oder die nächste Apotheke?","de-DE")})
    ]),
    ("Etap 5: Powrót na lotnisko i droga do domu", [
        ("O której odjeżdża pierwszy/ostatni autobus na lotnisko?", {"en":("What time does the first/last bus to the airport leave?","en-US"),"it":("A che ora parte il primo/ultimo autobus per l'aeroporto?","it-IT"),"es":("¿A qué hora sale el primer/último autobús al aeropuerto?","es-ES"),"de":("Wann fährt der erste/letzte Bus zum Flughafen ab?","de-DE")}),
        ("Czy może Pan zamówić dla mnie taksówkę na lotnisko na godzinę...?", {"en":("Can you order a taxi to the airport for me at... o'clock?","en-US"),"it":("Può chiamarmi un taxi per l'aeroporto alle ore...?","it-IT"),"es":("¿Puede pedir un taxi al aeropuerto para mí a las...?","es-ES"),"de":("Können Sie mir ein Taxi zum Flughafen für ... Uhr bestellen?","de-DE")})
    ])
])

def generuj_panel_asystenta_html():
    """Dokumentacja funkcji generuj_panel_asystenta_html."""
    naglowek_lang = """<div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;padding-bottom:6px;border-bottom:1px solid #30363d'>
      <span style='font-size:0.78rem;color:#8b949e'>Język rozmówek w trasie:</span>
      <select id='assistLangSel' onchange='zmienJezykPomocy(this.value)' style='width:auto;padding:4px 8px;font-weight:bold'>
        <option value='en'>🇬🇧 English</option><option value='it'>🇮🇹 Italiano</option>
        <option value='es'>🇪🇸 Español</option><option value='de'>🇩🇪 Deutsch</option>
      </select></div>"""
    sekcje = [naglowek_lang]
    for etap_tytul, pytania in ETAPY_ROZMOWKI:
        karty_q = []
        for pl_txt, tlum in pytania:
            wiersze_lang = []
            for kod, (zdanie, voice) in tlum.items():
                bezp_z = zdanie.replace("'", "\\'")
                wiersze_lang.append(
                    f"<div class='lang-item' data-lang='{kod}' style='display:{'block' if kod=='en' else 'none'};margin-top:5px;padding:6px;background:#161b22;border-radius:6px'>"
                    f"<div style='font-size:0.95rem;font-weight:bold;color:#74c69d'>{zdanie}</div>"
                    f"<button type='button' class='sec' style='margin-top:4px;padding:3px 8px;font-size:0.72rem' onclick=\"mow('{bezp_z}','{voice}')\">🔊 Wymów na głos</button></div>"
                )
            karty_q.append(f"<div style='margin-bottom:8px;padding-bottom:6px;border-bottom:1px solid #21262d'><div style='font-size:0.78rem;color:#c9d1d9'>🇵🇱 {pl_txt}</div>{''.join(wiersze_lang)}</div>")
        sekcje.append(f"<details style='margin-bottom:6px'><summary>{etap_tytul}</summary><div style='margin-top:6px'>{''.join(karty_q)}</div></details>")
    return "".join(sekcje)

def generuj_tlumacz_na_zywo_html():
    """Generuje panel dwustronnego tłumacza głosowego (Polski <-> Język obcy)."""
    return """<div style='background:#161b22;border:1px solid #30363d;border-radius:10px;padding:10px;margin-bottom:10px'>
      <div style='font-size:0.8rem;color:#58a6ff;font-weight:bold;margin-bottom:6px'>🎙️ Tłumacz rozmowy na żywo (w obie strony):</div>
      <div style='display:grid;grid-template-columns:1fr 1fr;gap:8px'>
        <button type='button' class='go' style='padding:10px 6px;font-size:0.8rem' onclick='sluchajRozmowy("PL_TO_OBCY")'>🇵🇱 Mów po polsku</button>
        <button type='button' class='sec' style='padding:10px 6px;font-size:0.8rem' onclick='sluchajRozmowy("OBCY_TO_PL")'>🌍 Mów w obcym</button>
      </div>
      <div id='liveChatBox' style='margin-top:8px;padding:8px;background:#0d1117;border-radius:8px;font-size:0.85rem;min-height:38px;color:#c9d1d9'>Dotknij mikrofonu powyżej, aby rozpocząć rozmowę...</div>
    </div>"""
