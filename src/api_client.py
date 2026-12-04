"""
Moduł: api_client.py
Opis: Obsługuje komunikację z SerpApi (google_travel_explore oraz google_flights),
      sprawdza saldo darmowych wyszukiwań (0 tokenów), zarządza 7-dniową pamięcią
      podręczną (Cache), generuje bezpośrednie linki rezerwacyjne oraz wylicza realny
      czas netto w mieście z uwzględnieniem transferu lotniskowego i powrotu do Wrocławia.
"""
import os
import json
import urllib.parse
from datetime import date, datetime
import requests
from config import API_KEY, API_KEYS, API_URL, ACCOUNT_URL, CACHE_FILE, LIMIT_MIESIECZNY, REZERWA_RECZNA_MIN


def pobierz_aktywny_klucz():
    """Zwraca pierwszy klucz z listy API_KEYS, który ma jeszcze dostępne wyszukiwania."""
    for klucz in API_KEYS:
        try:
            r = requests.get(ACCOUNT_URL, params={"api_key": klucz}, timeout=8).json()
            left = int(r.get("plan_searches_left") or r.get("total_searches_left", 0))
            if left > 0:
                return klucz
        except Exception:
            continue
    return API_KEYS[0]

def pobierz_saldo_tokenow():
    """Sumuje pozostałe darmowe zapytania ze wszystkich kont zapisanych w API_KEYS."""
    suma_poz, suma_uzyto = 0, 0
    for klucz in API_KEYS:
        try:
            r = requests.get(ACCOUNT_URL, params={"api_key": klucz}, timeout=8).json()
            suma_poz += int(r.get("plan_searches_left") or r.get("total_searches_left", 0))
            suma_uzyto += int(r.get("this_month_usage", 0))
        except Exception:
            pass
    limit_razem = LIMIT_MIESIECZNY * len(API_KEYS)
    dostepne_automat = max(0, suma_poz - REZERWA_RECZNA_MIN)
    return {"ok": True, "pozostalo": suma_poz, "uzyto": suma_uzyto, "limit": limit_razem, "rezerwa_reczna": REZERWA_RECZNA_MIN, "pula_automat": dostepne_automat}


def link_przewoznika(linia, st, cel, w, p):
    """Generuje czysty, bezpośredni link HTTPS do wyszukiwarki Ryanair, Wizz Air lub Google Flights."""
    l = linia.lower()
    if "ryanair" in l and len(cel) == 3:
        b = "https://" + "://ryanair.com"
        return f"{b}?adults=1&teens=0&children=0&infants=0&dateOut={w}&dateIn={p}&isConnectedFlight=false&discount=0&promoCode=&isReturn=true&originIata={st}&destinationIata={cel}"
    if "wizz" in l and len(cel) == 3:
        b = "https://" + "://wizzair.com"
        return f"{b}/{st}/{cel}/{w}/{p}/1/0/0/null"
    q = urllib.parse.quote(f"Flights from {st} to {cel} on {w} returning {p}")
    return ("https://" + "://google.com") + f"?q={q}&curr=PLN"


def dociagnij_jeden_lot(st, kod, w, p, gw="", gp="", stops=1):
    """Pobiera dokładne godziny wylotu/lądowania i numery rejsów w obie strony dla 1 trasy."""
    p_det = {
        "engine": "google_flights", "departure_id": st, "arrival_id": kod,
        "outbound_date": w, "return_date": p, "stops": stops,
        "currency": "PLN", "hl": "pl", "api_key": pobierz_aktywny_klucz()
    }
    if gw: p_det["outbound_times"] = gw
    if gp: p_det["return_times"] = gp
    try:
        r1 = requests.get(API_URL, params=p_det, timeout=20).json()
        l1 = (r1.get("best_flights") or []) + (r1.get("other_flights") or [])
        if not l1 or not l1[0].get("flights"):
            return None
        b = l1[0]
        tm = b["flights"][0]
        t_arr = tm.get("arrival_airport", {}).get("time", "")
        gt = f"{tm.get('departure_airport',{}).get('time','')[-5:]} -> {t_arr[-5:]} ({tm.get('flight_number','')})"
        gp_txt, p_dep, p_arr = "sprawdź w linku", "", ""
        if b.get("departure_token"):
            r2 = requests.get(API_URL, params=dict(p_det, departure_token=b["departure_token"]), timeout=20).json()
            l2 = (r2.get("best_flights") or []) + (r2.get("other_flights") or [])
            if l2 and l2[0].get("flights"):
                p_el = l2[0]["flights"][-1]
                p_dep = p_el.get("departure_airport", {}).get("time", "")
                p_arr = p_el.get("arrival_airport", {}).get("time", "")
                gp_txt = f"{p_dep[-5:]} -> {p_arr[-5:]} ({p_el.get('flight_number','')})"
        return {"cena": b.get("price"), "gt": gt, "gp": gp_txt, "linia": tm.get("airline", "?"), "t_arr": t_arr, "p_dep": p_dep, "p_arr": p_arr}
    except Exception:
        return None


def oblicz_czas_netto_i_powrot(w, pw, et, t_arr, p_dep, p_arr, tr_min, doj_wro_h, czy_ostatni_dzien_przed_praca):
    """
    Oblicza realny czas na zwiedzanie po odjęciu transferów oraz sprawdza,
    czy po wylądowaniu na obcym lotnisku (np. BER/KTW) użytkownik zdąży wrócić do Wrocławia przed pracą.
    """
    ostrzezenie_powrot = ""
    if p_arr and czy_ostatni_dzien_przed_praca and doj_wro_h > 1.0:
        try:
            dt_lad = datetime.strptime(p_arr, "%Y-%m-%d %H:%M")
            godz_w_wro = dt_lad.hour + (dt_lad.minute / 60.0) + doj_wro_h + 0.5
            if godz_w_wro > 23.5:
                ostrzezenie_powrot = f"⚠️ Powrót do WRO ok. {int(godz_w_wro%24):02d}:00 (mało snu przed zmianą R!)"
        except Exception:
            pass

    try:
        dt1 = datetime.strptime(t_arr, "%Y-%m-%d %H:%M")
        dt2 = datetime.strptime(p_dep, "%Y-%m-%d %H:%M")
        n_min = int((dt2 - dt1).total_seconds() / 60) - (2 * tr_min + 90)
        if n_min <= 0:
            return "⚠️ Za mało czasu na zwiedzanie!", "#ff758f", ostrzezenie_powrot
        return f"~{n_min//60}h {n_min%60:02d}m w mieście", ("#74c69d" if n_min >= 360 else "#ffd166"), ostrzezenie_powrot
    except Exception:
        dni = (date.fromisoformat(pw) - date.fromisoformat(w)).days
        strata_doj = int(doj_wro_h * 2) if doj_wro_h > 1.0 else 0
        if dni == 0:
            return f"szac. ~{max(2, 10 - strata_doj)}h (1 dzień)", "#ffd166", ostrzezenie_powrot
        if dni == 1 and "CB:" in et:
            return f"szac. ~{max(4, 15 - strata_doj)}h (noc)", "#74c69d", ostrzezenie_powrot
        return f"szac. ~{dni} dni (dojazd z WRO: {doj_wro_h}h)", "#74c69d", ostrzezenie_powrot


def wczytaj_bezpieczny_cache(sciezka):
    """Wczytuje bazę ofert z pliku JSON, a w razie uszkodzenia przywraca kopię zapasową .bak."""
    import shutil
    for f in [sciezka, sciezka + ".bak"]:
        if os.path.exists(f):
            try:
                data = json.load(open(f, encoding="utf-8"))
                if isinstance(data, dict):
                    return data
            except Exception:
                continue
    return {}


def zapisz_bezpieczny_cache(sciezka, dane):
    """Zapisuje bazę ofert atomowo i tworzy kopię zapasową .bak."""
    import shutil
    tmp = sciezka + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fp:
        json.dump(dane, fp, ensure_ascii=False)
    if os.path.exists(sciezka):
        shutil.copy2(sciezka, sciezka + ".bak")
    os.replace(tmp, sciezka)
