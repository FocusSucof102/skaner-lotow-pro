import urllib.parse

BAZA_ATRAKCJI = {
    "DREZNO": {
        "TOP": [("Pałac Zwinger i Galeria Starych Mistrzów","🚶 10 min spacerem z Dresden Hbf","Zwinger Dresden"),("Kościół Frauenkirche i plac Neumarkt","🚶 8 min pieszo ze Zwingeru","Frauenkirche Dresden"),("Taras Brühla nad Łabą","🚶 4 min pieszo od Frauenkirche","Brühlsche Terrasse Dresden")],
        "WIDOKI": [("Taras Brühla (panorama rzeki i mostów)","🚶 15 min spacerem z centrum","Brühlsche Terrasse Dresden"),("Most Augusta i widok z Neustadt","🚶 6 min pieszo przez most","Augustusbrücke Dresden"),("Wielki Ogród (Großer Garten)","🚋 Tramwaj 10/13 (8 min)","Großer Garten Dresden")],
        "SMAKI": [("Pasaż Kunsthofpassage w Neustadt","🚋 Tramwaj 7/8 (10 min)","Kunsthofpassage Dresden"),("Restauracja Pulverturm przy Frauenkirche","🚶 W centrum Starego Miasta","Pulverturm an der Frauenkirche"),("Kawiarnia Schinkelwache przy Operze","🚶 3 min od Zwingeru","Theaterplatz Dresden")],
        "KULTURA": [("Opera Sempera (Semperoper)","🚶 3 min od Zwingeru","Semperoper Dresden"),("Zamek Rezydencyjny i Zielone Sklepienie","🚶 4 min pieszo","Residenzschloss Dresden"),("Orszak Książęcy (Fürstenzug)","🚶 2 min pieszo","Fürstenzug Dresden")]
    },
    "BERLIN": {
        "TOP": [("Brama Brandenburska i Plac Paryski","🚇 S-Bahn / U5 (5 min z Hbf)","Brandenburg Gate Berlin"),("Reichstag (gmach parlamentu)","🚶 5 min spacerem od Bramy","Reichstag Building Berlin"),("Pomnik Pomordowanych Żydów Europy","🚶 6 min pieszo na południe","Memorial to the Murdered Jews of Europe")],
        "WIDOKI": [("Wieża Telewizyjna na Alexanderplatz","🚇 S-Bahn (6 min)","Berliner Fernsehturm"),("East Side Gallery nad Szprewą","🚇 S-Bahn Ostbahnhof (8 min)","East Side Gallery Berlin"),("Park Tiergarten i Kolumna Zwycięstwa","🚶 15 min spacerem aleją","Victory Column Berlin")],
        "SMAKI": [("Curry 36 przy Mehringdamm","🚇 U6 Mehringdamm (12 min)","Curry 36 Mehringdamm Berlin"),("Markthalle Neun na Kreuzbergu","🚇 U1 Görlitzer Bahnhof (15 min)","Markthalle Neun Berlin"),("Hackesche Höfe (dziedzińce i kawiarnie)","🚇 S-Bahn Hackescher Markt","Hackesche Höfe Berlin")],
        "KULTURA": [("Wyspa Muzeów i Katedra Berlińska","🚶 15 min spacerem","Museum Island Berlin"),("Checkpoint Charlie","🚇 U6 Kochstraße (10 min)","Checkpoint Charlie Berlin"),("Katedra Berlińska (Berliner Dom)","🚶 12 min pieszo","Berlin Cathedral")]
    },
    "WIEDEŃ": {
        "TOP": [("Katedra św. Szczepana (Stephansplatz)","🚇 Metro U1 (8 min z dworca)","St. Stephen's Cathedral Vienna"),("Pałac Hofburg i ulica Graben","🚶 6 min spacerem od Katedry","Hofburg Vienna"),("Pałac Schönbrunn i ogrody","🚇 Metro U4 Schönbrunn (15 min)","Schönbrunn Palace Vienna")],
        "WIDOKI": [("Belweder (pałac i ogrody)","🚶 10 min spacerem od Wien Hbf","Belvedere Palace Vienna"),("Prater i Diabelski Młyn","🚇 Metro U1 Praterstern (10 min)","Wiener Riesenrad"),("Taras na dachu muzeum Albertina","🚶 8 min pieszo z centrum","Albertina Vienna")],
        "SMAKI": [("Targ Naschmarkt","🚇 Metro U4 Kettenbrückengasse","Naschmarkt Vienna"),("Café Central (tort Sachera i kawa)","🚶 8 min od Stephansplatz","Café Central Vienna"),("Figlmüller (sznycel wiedeński)","🚶 3 min od Katedry","Figlmüller Wollzeile Vienna")],
        "KULTURA": [("Opera Wiedeńska","🚶 8 min pieszo od Katedry","Vienna State Opera"),("Dzielnica Muzeów (MuseumsQuartier)","🚇 Metro U2/U3 Volkstheater","MuseumsQuartier Vienna"),("Kościół św. Karola Boromeusza","🚶 10 min pieszo","Karlskirche Vienna")]
    },
    "BUDAPESZT": {
        "TOP": [("Budynek Parlamentu nad Dunajem","🚇 Metro M2 Kossuth Lajos tér","Hungarian Parliament Building"),("Baszta Rybacka na Wzgórzu Zamkowym","🚌 Autobus 16 lub spacer mostem","Fisherman's Bastion Budapest"),("Most Łańcuchowy i Bazylika św. Stefana","🚶 12 min spacerem","St. Stephen's Basilica Budapest")],
        "WIDOKI": [("Wzgórze Gellérta i Cytadela","🚶 15 min spacerem pod górę","Gellért Hill Budapest"),("Wyspa Małgorzaty","🚋 Tramwaj 4/6 (10 min)","Margaret Island Budapest"),("Promenada Naddunajska","🚶 5 min od Parlamentu","Shoes on the Danube Bank")],
        "SMAKI": [("Wielka Hala Targowa (langosz i gulasz)","🚇 Metro M4 Fővám tér","Central Market Hall Budapest"),("Dzielnica Żydowska i Szimpla Kert","🚶 10 min z centrum","Szimpla Kert Budapest"),("Cukiernia Gerbeaud na Vörösmarty","🚶 W sercu deptaka Váci","Café Gerbeaud Budapest")],
        "KULTURA": [("Łaźnie termalne Széchenyi","🚇 Metro M1 Széchenyi fürdő","Széchenyi Thermal Bath"),("Zamek Królewski w Budzie","🚡 Kolejka Sikló lub spacer","Buda Castle Budapest"),("Węgierska Opera Państwowa","🚇 Metro M1 Opera","Hungarian State Opera")]
    },
    "PRG": {
        "TOP": [("Most Karola i Rynek Staromiejski","🚶 12 min pieszo z dworca","Old Town Square Prague"),("Zamek na Hradczanach","🚋 Tramwaj 22 (15 min)","Prague Castle"),("Zegar Astronomiczny Orloj","🚶 W centrum Starego Miasta","Prague Astronomical Clock")],
        "WIDOKI": [("Wzgórze Petřín i wieża widokowa","🚡 Kolejka linowa lub 20 min spaceru","Petřín Lookout Tower Prague"),("Ogrody Letenské sady","🚶 15 min spacerem","Letná Park Prague"),("Wyspa Kampa","🚶 5 min od Mostu Karola","Kampa Island Prague")],
        "SMAKI": [("Lokál Dlouhááá (pilzner i smażony ser)","🚶 6 min od Rynku","Lokál Dlouhááá Prague"),("Kawiarnia Café Louvre","🚶 10 min pieszo","Café Louvre Prague"),("Targ nad Wełtawą Náplavka","🚇 Metro B Karlovo náměstí","Náplavka Prague")],
        "KULTURA": [("Dzielnica Żydowska Josefov","🚶 7 min od Rynku","Josefov Prague"),("Muzeum Narodowe na Placu Wacława","🚇 Metro A/C Muzeum","National Museum Prague"),("Biblioteka Klementinum","🚶 4 min od Mostu Karola","Clementinum Prague")]
    }
}

def generuj_plan_zwiedzania_html(uid, kod, cel_nazwa, pobyt_h=12, punkt_startowy=""):
    k = str(kod or "").strip().upper()
    miasto_raw = str(cel_nazwa or k).split("—")[0].strip()
    if len(miasto_raw) > 4 and miasto_raw[3] == " " and miasto_raw[:3].isupper():
        miasto_raw = miasto_raw[4:].strip()
    miasto = miasto_raw.split("(")[0].strip()
    klucz = "PRG" if "PRAG" in miasto.upper() else (miasto.upper() if miasto.upper() in BAZA_ATRAKCJI else k)
    dane = BAZA_ATRAKCJI.get(klucz) or {
        "TOP": [(f"Stare Miasto i Główny Rynek ({miasto})","🚶 10–15 min spokojnego spaceru",f"Old Town {miasto}"),(f"Katedra / Zamek w centrum ({miasto})","🚶 8 min pieszo",f"Cathedral {miasto}"),(f"Bulwary lub park miejski ({miasto})","🚶 12 min pieszo",f"City Park {miasto}"),(f"Dzielnica historyczna i rynek boczny ({miasto})","🚶 10 min pieszo",f"Historic Square {miasto}")],
        "WIDOKI": [(f"Główny punkt widokowy w {miasto}","🚶 10 min pieszo",f"Viewpoint {miasto}"),(f"Spacer nad rzeką / wybrzeżem ({miasto})","🚶 15 min spokojnym tempem",f"Waterfront {miasto}"),(f"Taras / wzgórze widokowe ({miasto})","🚌 Autobus / tramwaj 10 min",f"Hill Viewpoint {miasto}")],
        "SMAKI": [(f"Lokalny targ miejski ({miasto})","🚶 10 min pieszo",f"Market {miasto}"),(f"Tradycyjna restauracja lokalna","🚶 W centrum",f"Traditional restaurant {miasto}"),(f"Historyczna kawiarnia w {miasto}","🚶 5 min spacerem",f"Historic Cafe {miasto}")],
        "KULTURA": [(f"Główne Muzeum Miejskie ({miasto})","🚇 Komunikacja miejska 10 min",f"Museum {miasto}"),(f"Dzielnica zabytkowa ({miasto})","🚶 10 min pieszo",f"Historic center {miasto}"),(f"Teatr / Opera w {miasto}","🚶 8 min pieszo",f"Opera House {miasto}")]
    }
    ile = 2 if pobyt_h <= 8 else (3 if pobyt_h <= 20 else 4)
    tryb_mapy = "walking" if str(kod).upper() == "BUS" else "transit"
    kats = (("TOP","🏛️ Top"),("WIDOKI","🌅 Widoki"),("SMAKI","🍕 Smaki"),("KULTURA","🎨 Kultura"))
    btns = "".join([f"<button type='button' class='pill {'active' if i==0 else ''}' style='padding:3px 7px;font-size:0.7rem' onclick=zmienPlanZwiedzania('{uid}','{kk}',this)>{et}</button>" for i, (kk, et) in enumerate(kats)])
    bloki = []
    for i, (kk, _) in enumerate(kats):
        lista = dane.get(kk, ())
        items_html = []
        for idx_a, (m, tr, p_g) in enumerate(lista):
            aid = f"{miasto}_{kk}_{idx_a}".replace("'", "")
            items_html.append(f"<li class='atr-item' data-miasto='{miasto}' data-aid='{aid}' data-gps='{p_g}' data-nazwa='{m}' style='margin-bottom:4px;list-style:none'><label style='display:inline-flex;align-items:flex-start;gap:6px;cursor:pointer;color:#e6edf3;font-size:0.78rem;margin:0'><input type='checkbox' class='atr-chk' data-aid='{aid}' onchange=oznaczZwiedzone(this,'{miasto}','{aid}') style='width:auto;margin-top:2px'><span><b>{m}</b> <span style='color:#8b949e'>({tr})</span></span></label></li>")
        bloki.append(f"<div class='plan-kat-{uid}' data-kat='{kk}' data-ile='{ile}' data-start='{punkt_startowy}' data-tryb='{tryb_mapy}' data-miasto='{miasto}' style='display:{'block' if i==0 else 'none'};margin-top:6px'><ul style='margin:4px 0 6px 2px;padding:0'>{''.join(items_html)}</ul><div style='display:flex;gap:8px;flex-wrap:wrap;align-items:center'><a class='gmaps-pin-link' href='#' target='_blank' rel='noopener noreferrer' onclick='otworzTraseSzpilki(this);return false;' style='background:#1f6feb;color:#fff;padding:5px 9px;border-radius:6px;text-decoration:none;font-size:0.73rem;font-weight:bold'>📍 Otwórz trasę ze szpilkami w Mapach Google ↗</a><button type='button' class='pill' style='padding:3px 7px;font-size:0.68rem' onclick='pokazZwiedzoneToggle(this)'>👁️ Pokaż zwiedzone</button></div></div>")
    return f"<div style='margin-top:8px;padding:8px;background:rgba(31,111,235,0.1);border:1px solid #1f6feb55;border-radius:8px'><div style='display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:4px'><b>🧭 Plan zwiedzania (~{int(pobyt_h)}h, spokojne tempo • ☑️ odhacz zwiedzone):</b><div style='display:flex;gap:4px;flex-wrap:wrap'>{btns}</div></div>{''.join(bloki)}</div>"
