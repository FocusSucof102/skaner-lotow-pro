import os, json, time
from datetime import datetime
import requests

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUND_CACHE = os.path.join(BASE_DIR, "baza_ladowe.json")

# Oficjalne UUID miast FlixBus (zweryfikowane na shop.flixbus.pl)
FLIX_IDS = {
    "WRO": "40de69f1-8646-11e6-9066-549f350fcb0c",
    "PRAG": "40de1ad1-8646-11e6-9066-549f350fcb0c",
    "DREZN": "40d901a5-8646-11e6-9066-549f350fcb0c",
    "BERLIN": "40d8f682-8646-11e6-9066-549f350fcb0c",
    "WIED": "40de5778-8646-11e6-9066-549f350fcb0c",
    "BUDAP": "40de652d-8646-11e6-9066-549f350fcb0c",
}

# Oficjalne ID stacji kolejowych UIC (Wroclaw Glowny -> europejskie dworce glowne)
DB_STATIONS = {
    "WRO": "5100069",
    "PRAG": "5400014",
    "DREZN": "8010085",
    "BERLIN": "8011160",
    "WIED": "8103000",
    "BUDAP": "5500003",
}

def _wczytaj_cache():
    if os.path.exists(GROUND_CACHE):
        try:
            return json.load(open(GROUND_CACHE, encoding="utf-8"))
        except Exception:
            pass
    return {}

def _zapisz_cache(d):
    try:
        open(GROUND_CACHE + ".tmp", "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False))
        os.replace(GROUND_CACHE + ".tmp", GROUND_CACHE)
    except Exception:
        pass

def pobierz_flixbus_live(klucz_miasta, wylot_iso, powrot_iso):
    """Pobiera prawdziwe kursy, godziny i ceny w PLN z API FlixBus dla konkretnych dat."""
    if klucz_miasta not in FLIX_IDS:
        return None
    cache = _wczytaj_cache()
    ck = f"FLX_{klucz_miasta}_{wylot_iso}_{powrot_iso}"
    now = time.time()
    if ck in cache and (now - cache[ck].get("ts", 0)) < 86400:
        return cache[ck]["dane"]

    hdrs = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
    url = "https://api.flixbus." + "com/search/service/v4/search"

    def _jeden_kierunek(from_id, to_id, dt_iso):
        d_pl = f"{dt_iso[8:10]}.{dt_iso[5:7]}.{dt_iso[0:4]}"
        params = {
            "from_city_id": from_id, "to_city_id": to_id,
            "departure_date": d_pl, "products": '{"adult":1}',
            "currency": "PLN", "locale": "pl", "search_by": "cities", "include_after_midnight_rides": 1
        }
        r = requests.get(url, params=params, headers=hdrs, timeout=8).json()
        opcje = []
        for trip in (r.get("trips") or []):
            for res in (trip.get("results") or {}).values():
                if res.get("status") != "available":
                    continue
                cena = float((res.get("price") or {}).get("total") or 0)
                dep = (res.get("departure") or {}).get("date", "")
                arr = (res.get("arrival") or {}).get("date", "")
                prz = int((res.get("transfer_type") or {}).get("count", 0)) if isinstance(res.get("transfer_type"), dict) else (0 if res.get("interconnection_transfers") in (None, []) else len(res.get("interconnection_transfers")))
                if cena > 0 and len(dep) >= 16 and len(arr) >= 16:
                    opcje.append((cena, dep[:16].replace("T", " "), arr[:16].replace("T", " "), prz))
        opcje.sort(key=lambda x: x[0])
        return opcje[0] if opcje else None

    try:
        tam = _jeden_kierunek(FLIX_IDS["WRO"], FLIX_IDS[klucz_miasta], wylot_iso)
        powr = _jeden_kierunek(FLIX_IDS[klucz_miasta], FLIX_IDS["WRO"], powrot_iso)
        if not tam or not powr:
            return None
        razem_pln = int(round(tam[0] + powr[0] + 5.69))
        t1_h, t1_p = tam[1][-5:], tam[2][-5:]
        p1_h, p1_p = powr[1][-5:], powr[2][-5:]
        dni_plus_tam = " (+1d)" if tam[2][:10] > tam[1][:10] else ""
        dni_plus_pow = " (+1d)" if powr[2][:10] > powr[1][:10] else ""
        prz_t = "bezp." if tam[3] == 0 else f"{tam[3]} przes."
        prz_p = "bezp." if powr[3] == 0 else f"{powr[3]} przes."
        wynik = {
            "cena": razem_pln,
            "gt": f"{t1_h} ➔ {t1_p}{dni_plus_tam} ({prz_t}, {tam[0]:.2f} zł)",
            "gp": f"{p1_h} ➔ {p1_p}{dni_plus_pow} ({prz_p}, {powr[0]:.2f} zł)",
            "t_arr": tam[2],
            "p_dep": powr[1],
            "live": True
        }
        cache[ck] = {"ts": now, "dane": wynik}
        _zapisz_cache(cache)
        return wynik
    except Exception:
        return None

def pobierz_pociag_live(klucz_miasta, wylot_iso, powrot_iso):
    """Pobiera prawdziwe godziny pociagow (PKP/KD/CD/OBB) z API Deutsche Bahn / HAFAS."""
    if klucz_miasta not in DB_STATIONS:
        return None
    cache = _wczytaj_cache()
    ck = f"TRN_{klucz_miasta}_{wylot_iso}_{powrot_iso}"
    now = time.time()
    if ck in cache and (now - cache[ck].get("ts", 0)) < 86400:
        return cache[ck]["dane"]

    url = "https://db.transport." + "rest/journeys"
    try:
        r1 = requests.get(url, params={"from": DB_STATIONS["WRO"], "to": DB_STATIONS[klucz_miasta], "departure": f"{wylot_iso}T06:00:00", "results": 2}, timeout=7).json()
        r2 = requests.get(url, params={"from": DB_STATIONS[klucz_miasta], "to": DB_STATIONS["WRO"], "departure": f"{powrot_iso}T14:00:00", "results": 2}, timeout=7).json()
        j1 = (r1.get("journeys") or [])[0]["legs"]
        j2 = (r2.get("journeys") or [])[0]["legs"]
        dep1 = j1[0]["departure"][:16].replace("T", " ")
        arr1 = j1[-1]["arrival"][:16].replace("T", " ")
        dep2 = j2[0]["departure"][:16].replace("T", " ")
        arr2 = j2[-1]["arrival"][:16].replace("T", " ")
        linia1 = " + ".join([l.get("line", {}).get("name", "PKP") for l in j1 if l.get("line")])
        linia2 = " + ".join([l.get("line", {}).get("name", "PKP") for l in j2 if l.get("line")])
        wynik = {
            "gt": f"{dep1[-5:]} ➔ {arr1[-5:]} ({linia1})",
            "gp": f"{dep2[-5:]} ➔ {arr2[-5:]} ({linia2})",
            "t_arr": arr1,
            "p_dep": dep2,
            "live": True
        }
        cache[ck] = {"ts": now, "dane": wynik}
        _zapisz_cache(cache)
        return wynik
    except Exception:
        return None
