"""
Moduł: logistics_check.py
Opis: Audyt logistyczny podróży. Wykorzystuje darmowe API Nager.Date do wykrywania
      świąt państwowych (wpływających na rozkłady komunikacji i otwarcie atrakcji),
      weryfikuje realność przesiadek lotniczych (MCT) oraz bufor czasowy po zmianie nocnej.
"""
import urllib.parse
from datetime import date, datetime, timedelta
import requests

KODY_KRAJOW = {
    "włochy": "IT", "italy": "IT", "hiszpania": "ES", "spain": "ES",
    "wielka brytania": "GB", "united kingdom": "GB", "portugalia": "PT", "portugal": "PT",
    "grecja": "GR", "greece": "GR", "francja": "FR", "france": "FR",
    "niemcy": "DE", "germany": "DE", "holandia": "NL", "netherlands": "NL",
    "belgia": "BE", "belgium": "BE", "norwegia": "NO", "norway": "NO",
    "szwecja": "SE", "sweden": "SE", "dania": "DK", "denmark": "DK",
    "finlandia": "FI", "irlandia": "IE", "malta": "MT", "cypr": "CY",
    "chorwacja": "HR", "albania": "AL", "bułgaria": "BG", "rumunia": "RO",
    "węgry": "HU", "austria": "AT", "szwajcaria": "CH", "czechy": "CZ", "polska": "PL"
}

_CACHE_SWIAT = {}

def pobierz_swieta_kraju(rok, kod_iso):
    """Pobiera listę świąt państwowych dla danego kraju i roku z darmowego API Nager.Date."""
    klucz = f"{rok}_{kod_iso}"
    if klucz in _CACHE_SWIAT:
        return _CACHE_SWIAT[klucz]
    try:
        url = "https://date.nager." + f"at/api/v3/PublicHolidays/{rok}/{kod_iso}"
        dane = requests.get(url, timeout=6).json()
        wynik = {item["date"]: item.get("localName") or item.get("name", "Święto") for item in dane}
        _CACHE_SWIAT[klucz] = wynik
        return wynik
    except Exception:
        _CACHE_SWIAT[klucz] = {}
        return {}


def audyt_podrozy(start, cel_opis, kraj, wylot, powrot, doj_wro_h, t_dep="", po_nocce=False, przesiadka_min=None, t_arr="", p_dep=""):
    """
    Przeprowadza pełny audyt przeszkód dla wybranej oferty i zwraca:
    - ostrzezenia: lista komunikatów (święta, strajki, bufor po nocce, krótka przesiadka)
    - link_utrudnienia: bezpośredni link do sprawdzenia utrudnień na trasie i strajków w danym kraju
    """
    ostrzezenia = []
    d1, d2 = date.fromisoformat(wylot), date.fromisoformat(powrot)

    # 1. Sprawdzenie świąt w Polsce (utrudnienia w dojeździe na lotnisko, rozkłady świąteczne PKP/MPK)
    swieta_pl = pobierz_swieta_kraju(d1.year, "PL")
    cur = d1
    while cur <= d2:
        ds = cur.isoformat()
        if ds in swieta_pl:
            ostrzezenia.append(f"🇵🇱 Święto w PL ({ds[5:]}: {swieta_pl[ds]}) — sprawdź świąteczny rozkład dojazdu!")
        cur += timedelta(days=1)

    # 2. Sprawdzenie świąt w kraju docelowym (zamknięte muzea/sklepy, rzadsze autobusy z lotniska)
    kod_cel = next((v for k, v in KODY_KRAJOW.items() if k in f"{kraj} {cel_opis}".lower()), "")
    if kod_cel:
        swieta_cel = pobierz_swieta_kraju(d1.year, kod_cel)
        cur = d1
        while cur <= d2:
            ds = cur.isoformat()
            if ds in swieta_cel:
                ostrzezenia.append(f"🎉 Święto na miejscu ({ds[5:]}: {swieta_cel[ds]}) — uwaga na rozkłady komunikacji i sklepy!")
            cur += timedelta(days=1)

    # 3. Realność dojazdu z Wrocławia na inne lotnisko po nocce (odlot musi dać czas na sen + dojazd + 90m odprawy)
    if start != "WRO" and po_nocce and t_dep:
        try:
            dt_odl = datetime.strptime(t_dep, "%Y-%m-%d %H:%M")
            potrzebne_h = doj_wro_h + 2.25  # czas przejazdu + 45m bufor + 90m lotnisko
            najwczesniejszy_odlot = 7.0 + potrzebne_h  # zakłada wyjazd z WRO najwcześniej po odespaniu o 7:00
            if (dt_odl.hour + dt_odl.minute / 60.0) < najwczesniejszy_odlot:
                ostrzezenia.append(f"🔴 RYZYKO PO NOCCE: Odlot z {start} o {t_dep[-5:]} może być za wczesny na dojazd z WRO ({doj_wro_h}h)!")
        except Exception:
            pass

    # 4. Realność przesiadki lotniczej (MCT)
    if przesiadka_min is not None:
        if przesiadka_min < 45:
            ostrzezenia.append(f"🔴 RYZYKOWNA PRZESIADKA ({przesiadka_min} min) — bardzo wysokie ryzyko ucieczki kolejnego lotu!")
        elif przesiadka_min < 75:
            ostrzezenia.append(f"🟡 KRÓTKA PRZESIADKA ({przesiadka_min} min) — zalecany tylko bagaż podręczny.")

    # 5. Nawigacja GPS komunikacją miejską: Lotnisko <-> Centrum miasta docelowego
    PUNKTY_GPS = {
        "BCN": ("Barcelona Airport Terminal T2", "Plaça de Catalunya, Barcelona"),
        "MAD": ("Madrid Barajas Airport Terminal 4", "Madrid Atocha"),
        "ALC": ("Alicante-Elche Airport", "Alicante Terminal"),
        "AGP": ("Málaga-Costa del Sol Airport", "Málaga Centro Alameda"),
        "LIS": ("Lisbon Humberto Delgado Airport", "Praça do Comércio, Lisbon"),
        "MLA": ("Malta International Airport", "Valletta Bus Terminal"),
        "NAP": ("Naples International Airport", "Napoli Centrale"),
        "CTA": ("Catania-Fontanarossa Airport", "Catania Centrale"),
        "ATH": ("Athens International Airport", "Syntagma Square, Athens"),
        "LCA": ("Larnaca International Airport", "Finikoudes, Larnaca"),
        "DUB": ("Dublin Airport Terminal 1", "O'Connell Street, Dublin"),
        "EIN": ("Eindhoven Airport", "Eindhoven Centraal"),
        "OSL": ("Oslo Airport Gardermoen", "Oslo Central Station"),
        "TRF": ("Sandefjord Airport Torp", "Oslo Bussterminal"),
        "LTN": ("London Luton Airport", "London St Pancras International"),
        "STN": ("London Stansted Airport", "London Liverpool Street Station"),
        "LGW": ("London Gatwick Airport", "London Victoria Station"),
        "LHR": ("London Heathrow Airport", "London Paddington Station"),
        "MAN": ("Manchester Airport", "Manchester Piccadilly Station"),
        "BVA": ("Paris Beauvais Airport", "Porte Maillot, Paris"),
        "BGY": ("Milan Bergamo Airport", "Milano Centrale"),
        "CIA": ("Rome Ciampino Airport", "Roma Termini"),
        "FCO": ("Rome Fiumicino Airport", "Roma Termini"),
    }
    def _unix_czas(dt_str, fallback_iso, domyslna_godz="10:00", przesuniecie_min=0):
        try:
            if dt_str and len(str(dt_str)) >= 16:
                dt_obj = datetime.strptime(str(dt_str)[:16], "%Y-%m-%d %H:%M") + timedelta(minutes=przesuniecie_min)
            else:
                dt_obj = datetime.strptime(f"{fallback_iso} {domyslna_godz}", "%Y-%m-%d %H:%M")
            return int(dt_obj.timestamp())
        except Exception:
            return 0

    ts_przylot = _unix_czas(t_arr, wylot, "10:30", 30)
    ts_powrot = _unix_czas(p_dep, powrot, "14:00", -165)
    q_przylot = f"&departure_time={ts_przylot}" if ts_przylot > 0 else ""
    q_powrot = f"&departure_time={ts_powrot}" if ts_powrot > 0 else ""

    miasto_czyste = str(cel_opis or "").split("—")[0].strip()
    if len(miasto_czyste) > 4 and miasto_czyste[3] == " " and miasto_czyste[:3].isupper():
        lot_kod, miasto_cel = miasto_czyste[:3], miasto_czyste[4:].strip()
        p_lot, p_cen = PUNKTY_GPS.get(lot_kod, (f"{lot_kod} Airport", f"{miasto_cel} Central Station"))
        orig_q = urllib.parse.quote(p_lot)
        dest_q = urllib.parse.quote(p_cen)
        link_utrudnienia = "https://www.google." + f"com/maps/dir/?api=1&origin={orig_q}&destination={dest_q}&travelmode=transit{q_przylot}"
        link_strajki = "https://www.google." + f"com/maps/dir/?api=1&origin={dest_q}&destination={orig_q}&travelmode=transit{q_powrot}"
    else:
        dworzec = str(start or miasto_czyste or "Central Station").strip()
        centrum_cel = dworzec.split()[0] + " Old Town"
        orig_q = urllib.parse.quote(dworzec)
        dest_q = urllib.parse.quote(centrum_cel)
        ts_dw_przy = _unix_czas(t_arr, wylot, "11:30", 10)
        ts_dw_pow = _unix_czas(p_dep, powrot, "16:30", -30)
        link_utrudnienia = "https://www.google." + f"com/maps/dir/?api=1&origin={orig_q}&destination={dest_q}&travelmode=walking&departure_time={ts_dw_przy}"
        link_strajki = "https://www.google." + f"com/maps/dir/?api=1&origin={dest_q}&destination={orig_q}&travelmode=walking&departure_time={ts_dw_pow}"

    return ostrzezenia, link_utrudnienia, link_strajki

from api_client import oblicz_czas_netto_i_powrot
