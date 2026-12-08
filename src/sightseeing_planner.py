import urllib.parse

BAZA_ATRAKCJI = {
    "BCN": {
        "TOP": [("Sagrada Família","🚇 Metro L2/L5 (15 min z centrum)"),("Dzielnica Gotycka & La Rambla","🚶 15 min spacerem"),("Park Güell","🚌 Autobus V19 / Metro L3 (20 min)")],
        "WIDOKI": [("Bunkers del Carmel (panorama 360°)","🚌 Autobus V17 + 10 min spaceru"),("Wzgórze Montjuïc i Magiczna Fontanna","🚇 Metro L1/L3 Espanya"),("Plaża Barceloneta & Port Vell","🚶 20 min spacerem wzdłuż wybrzeża")],
        "SMAKI": [("Targ La Boqueria (tapas i świeże owoce)","🚶 Przy La Rambla"),("Dzielnica El Born (bary pintxos i kawiarnie)","🚶 8 min pieszo z Gotyku"),("Churros z gorącą czekoladą w Granja Dulcinea","🚶 5 min pieszo")],
        "KULTURA": [("Casa Batlló & Passeig de Gràcia","🚇 Metro L3 Passeig de Gràcia"),("Muzeum Picassa w El Born","🚶 10 min pieszo"),("Katedra św. Eulalii i krużganki","🚶 5 min pieszo")]
    },
    "ALC": {
        "TOP": [("Zamek św. Barbary (Castillo de Santa Bárbara)","🛗 Winda z plaży lub 20 min spaceru"),("Promenada Explanada de España","🚶 8 min pieszo z centrum"),("Stare Miasto El Barrio (Santa Cruz)","🚶 6 min pieszo pod górę")],
        "WIDOKI": [("Punkt widokowy Mirador de Santa Cruz","🚶 10 min spokojnym krokiem"),("Plaża Postiguet & Marina","🚶 5 min pieszo"),("Wyspa Tabarca (rejs katamaranem 45 min)","⛵ Z portu w Alicante (tylko przy pobycie >12h)")],
        "SMAKI": [("Mercado Central de Alicante (owoce morza i sery)","🚶 10 min pieszo"),("Calle Castaños (lokalne tapas w cieniu)","🚶 5 min pieszo"),("Lody rzemieślnicze Livanti na Explanadzie","🚶 Przy promenadzie")],
        "KULTURA": [("Muzeum Archeologiczne MARQ","🚋 Tramwaj L1/L3 (8 min)"),("Bazylika Santa María","🚶 4 min pieszo"),("Muzeum Sztuki Współczesnej MACA","🚶 3 min pieszo")]
    },
    "BGY": {
        "TOP": [("Città Alta (Górne Miasto) i Piazza Vecchia","🚡 Kolejka Funicolare (5 min)"),("Mury Weneckie (UNESCO) wokół Città Alta","🚶 15 min spokojnego spaceru"),("Katedra w Bergamo & Cappella Colleoni","🚶 2 min pieszo od Piazza Vecchia")],
        "WIDOKI": [("Zamek San Vigilio (panorama Alp i miasta)","🚡 Druga kolejka Funicolare (5 min)"),("Rocca di Bergamo (taras widokowy)","🚶 8 min pieszo"),("Spacer aleją Viale delle Mura o zachodzie słońca","🚶 12 min pieszo")],
        "SMAKI": [("Piekarnia Il Fornaio (lokalna focaccia i polenta)","🚶 Na głównej uliczce Via Gombito"),("Lody Stracciatella w miejscu ich wynalezienia (La Marianna)","🚶 10 min spacerem murami"),("Trattoria w Città Bassa (pierogi Casoncelli)","🚡 Zjazd kolejką w dół (5 min)")],
        "KULTURA": [("Accademia Carrara (malarstwo renesansowe)","🚶 15 min pieszo z centrum"),("Bazylika Santa Maria Maggiore","🚶 Przy Piazza Vecchia"),("Campanone (wieża miejska z dzwonem)","🚶 1 min pieszo")]
    },
    "CIA": {
        "TOP": [("Koloseum i Forum Romanum","🚇 Metro B Colosseo"),("Fontanna di Trevi i Panteon","🚶 15 min spacerem"),("Plac Hiszpański i Piazza Navona","🚶 10 min spacerem")],
        "WIDOKI": [("Taras Pincio nad Piazza del Popolo","🚶 10 min od Schodów Hiszpańskich"),("Ogród Pomarańczowy (Giardino degli Aranci) na Awentynie","🚶 15 min spacerem"),("Zamek Świętego Anioła i most na Tybrze","🚶 12 min od Piazza Navona")],
        "SMAKI": [("Dzielnica Zatybrze (Trastevere) — prawdziwa carbonara","🚋 Tramwaj 8 (10 min)"),("Tiramisu w Pompi lub Two Sizes przy Piazza Navona","🚶 3 min pieszo"),("Kawa espresso przy barze w Sant'Eustachio","🚶 2 min od Panteonu")],
        "KULTURA": [("Muzea Watykańskie i Bazylika św. Piotra","🚇 Metro A Ottaviano"),("Galeria Borghese (rezerwacja z wyprzedzeniem)","🚌 Autobus 910 / spacer przez park"),("Bazylika Santa Maria in Trastevere","🚶 W sercu Zatybrza")]
    },
    "PRG": {
        "TOP": [("Most Karola i Stare Miasto (Rynek Staromiejski)","🚶 12 min pieszo z dworca"),("Zamek na Hradczanach i Katedra św. Wita","🚋 Tramwaj 22 (15 min) lub 20 min spaceru"),("Zegar Astronomiczny Orloj","🚶 W centrum Starego Miasta")],
        "WIDOKI": [("Wzgórze Petřín i wieża widokowa","🚡 Kolejka linowa lub 20 min spacerem przez park"),("Ogrody Letenské sady (widok na wszystkie mosty)","🚶 15 min spacerem nad Wełtawą"),("Wyspa Kampa i ściana Johna Lennona","🚶 5 min od Mostu Karola")],
        "SMAKI": [("Lokál Dlouhááá (świeży pilzner i smażony ser)","🚶 6 min od Rynku"),("Targ nad Wełtawą Náplavka (sobota)","🚇 Metro B Karlovo náměstí"),("Kawiarnia Café Louvre (tradycyjny strudel)","🚶 10 min pieszo")],
        "KULTURA": [("Dzielnica Żydowska Josefov","🚶 7 min od Rynku"),("Muzeum Narodowe na Placu Wacława","🚇 Metro A/C Muzeum"),("Biblioteka Klementinum (barokowa sala)","🚶 4 min od Mostu Karola")]
    }
}

def generuj_plan_zwiedzania_html(uid, kod, cel_nazwa, pobyt_h=12):
    k = str(kod or "").strip().upper()
    if k == "FCO": k = "CIA"
    miasto = str(cel_nazwa or k).split("—")[0].strip()
    if len(miasto) > 4 and miasto[3] == " " and miasto[:3].isupper():
        miasto = miasto[4:].strip()
    dane = BAZA_ATRAKCJI.get(k) or {
        "TOP": [(f"Stare Miasto i Główny Rynek w {miasto}","🚶 10–15 min spokojnego spaceru z centrum"),(f"Katedra / Zamek i główny deptak ({miasto})","🚶 8 min pieszo"),(f"Bulwary lub park miejski ({miasto})","🚶 12 min pieszo")],
        "WIDOKI": [(f"Główny punkt widokowy / wieża w {miasto}","🚶 10 min pieszo lub komunikacją miejską"),(f"Spacer nad rzeką / wybrzeżem ({miasto})","🚶 15 min spokojnym tempem"),(f"Dzielnica widokowa o zachodzie słońca","🚌 Autobus / tramwaj 10 min")],
        "SMAKI": [(f"Lokalny targ miejski w {miasto} (przekąski i produkty regionalne)","🚶 10 min pieszo"),(f"Tradycyjna restauracja / bistro z kuchnią lokalną","🚶 W centrum"),(f"Historyczna kawiarnia / cukiernia w {miasto}","🚶 5 min spacerem")],
        "KULTURA": [(f"Główne Muzeum Narodowe / Miejskie ({miasto})","🚇 Komunikacja miejska 10 min"),(f"Dzielnica zabytkowa i galeria sztuki","🚶 10 min pieszo"),(f"Zabytkowy kościół / pałac w centrum","🚶 6 min pieszo")]
    }
    ile = 2 if pobyt_h <= 8 else (3 if pobyt_h <= 20 else 4)
    tempo_txt = f"Spokojne tempo dopasowane do czasu na miejscu (~{int(pobyt_h)}h): bez pośpiechu"
    kats = [("TOP","🏛️ Top"),("WIDOKI","🌅 Widoki"),("SMAKI","🍕 Smaki"),("KULTURA","🎨 Kultura")]
    btns = "".join([
        f"<button type='button' class='pill {'active' if i==0 else ''}' style='padding:3px 7px;font-size:0.7rem' onclick=\"zmienPlanZwiedzania('{uid}','{kk}',this)\">{et}</button>"
        for i, (kk, et) in enumerate(kats)
    ])
    bloki = []
    for i, (kk, _) in enumerate(kats):
        lista = dane.get(kk, [])[:ile]
        li = "".join([f"<li><b>{m}</b> <span style='color:#8b949e'>({tr})</span></li>" for m, tr in lista])
        q_maps = urllib.parse.quote(f"Top attractions in {miasto}")
        lk_m = "https://www.google." + f"com/maps/search/?api=1&query={q_maps}"
        bloki.append(f"<div class='plan-kat-{uid}' data-kat='{kk}' style='display:{'block' if i==0 else 'none'};margin-top:6px'><ul style='margin:4px 0 4px 18px;padding:0'>{li}</ul><a href='{lk_m}' target='_blank' rel='noopener noreferrer' style='color:#74c69d;font-size:0.72rem'>🗺️ Otwórz mapę atrakcji w {miasto} ↗</a></div>")
    return f"<div style='margin-top:8px;padding:8px;background:rgba(31,111,235,0.1);border:1px solid #1f6feb55;border-radius:8px'><div style='display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:4px'><b>🧭 Plan zwiedzania ({tempo_txt}):</b><div style='display:flex;gap:4px;flex-wrap:wrap'>{btns}</div></div>{''.join(bloki)}</div>"
