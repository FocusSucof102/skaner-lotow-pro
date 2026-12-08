import os, json, time
from datetime import datetime
import requests
from config import API_URL
from api_client import pobierz_aktywny_klucz

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUND_CACHE = os.path.join(BASE_DIR, "baza_ladowe.json")

CELE_TRANSIT = {
    "PRAG": ("Wrocław Główny, Poland", "Praha hlavní nádraží, Czechia", "Wrocław Dworzec Autobusowy, Poland", "ÚAN Florenc, Praha, Czechia"),
    "DREZN": ("Wrocław Główny, Poland", "Dresden Hauptbahnhof, Germany", "Wrocław Dworzec Autobusowy, Poland", "Dresden Bayrische Straße, Germany"),
    "BERLIN": ("Wrocław Główny, Poland", "Berlin Hauptbahnhof, Germany", "Wrocław Dworzec Autobusowy, Poland", "Berlin ZOB, Germany"),
    "WIED": ("Wrocław Główny, Poland", "Wien Hauptbahnhof, Austria", "Wrocław Dworzec Autobusowy, Poland", "Vienna International Busterminal Erdberg, Austria"),
    "BUDAP": ("Wrocław Główny, Poland", "Budapest-Nyugati, Hungary", "Wrocław Dworzec Autobusowy, Poland", "Budapest Népliget, Hungary"),
}

def _wczytaj_cache():
    if os.path.exists(GROUND_CACHE):
        try: return json.load(open(GROUND_CACHE, encoding="utf-8"))
        except Exception: pass
    return {}

def _zapisz_cache(d):
    try:
        open(GROUND_CACHE + ".tmp", "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False))
        os.replace(GROUND_CACHE + ".tmp", GROUND_CACHE)
    except Exception: pass

def pobierz_z_cache_ladowe(klucz_miasta, czy_bus, wylot_iso, powrot_iso):
    cache = _wczytaj_cache()
    ck = f"SERP_{'BUS' if czy_bus else 'TRN'}_{klucz_miasta}_{wylot_iso}_{powrot_iso}"
    return cache.get(ck, {}).get("dane")

def pobierz_flixbus_live(klucz_miasta, wylot_iso, powrot_iso):
    return pobierz_z_cache_ladowe(klucz_miasta, True, wylot_iso, powrot_iso)

def pobierz_pociag_live(klucz_miasta, wylot_iso, powrot_iso):
    return pobierz_z_cache_ladowe(klucz_miasta, False, wylot_iso, powrot_iso)

def dociagnij_rozklad_ladowy_serpapi(cel_opis, wylot_iso, powrot_iso):
    """Pobiera prawdziwy rozklad jazdy (FlixBus / PKP / KD) przez SerpApi Google Maps Transit (1 token)."""
    s = str(cel_opis or "").upper()
    kl = next((k for k in CELE_TRANSIT if k in s), "PRAG")
    czy_bus = ("AUTOBUS" in s or "FLIX" in s)
    cache = _wczytaj_cache()
    ck = f"SERP_{'BUS' if czy_bus else 'TRN'}_{kl}_{wylot_iso}_{powrot_iso}"
    if ck in cache and cache[ck].get("dane"):
        return cache[ck]["dane"]

    st_p, cel_p, st_b, cel_b = CELE_TRANSIT[kl]
    orig = st_b if czy_bus else st_p
    dest = cel_b if czy_bus else cel_p
    klucz_api = pobierz_aktywny_klucz()

    def _zapytaj_kierunek(o_pt, d_pt, dt_iso, godz_h):
        ts = int(datetime.strptime(f"{dt_iso} {godz_h}", "%Y-%m-%d %H:%M").timestamp())
        params = {
            "engine": "google_maps_directions",
            "start_addr": o_pt, "end_addr": d_pt,
            "travel_mode": 3, "departure_time": ts,
            "hl": "pl", "api_key": klucz_api
        }
        r = requests.get(API_URL, params=params, timeout=20).json()
        trasy = r.get("directions") or []
        if not trasy:
            return None
        t0 = trasy[0]
        czas_txt = t0.get("formatted_duration") or ""
        kroki = t0.get("trips") or t0.get("steps") or []
        linie = []
        for kr in kroki:
            td = kr.get("transit_details") or kr
            ag = (td.get("service_provider") or {}).get("name") or td.get("title") or ""
            if ag and ag not in linie:
                linie.append(ag)
        op_linie = " + ".join(linie[:3]) if linie else ("FlixBus" if czy_bus else "PKP / Koleje")
        dep_t = (t0.get("departure_time") or {}).get("text") or godz_h
        arr_t = (t0.get("arrival_time") or {}).get("text") or ""
        return f"{dep_t} ➔ {arr_t} ({op_linie}, {czas_txt})".strip()

    try:
        gt = _zapytaj_kierunek(orig, dest, wylot_iso, "06:30")
        gp = _zapytaj_kierunek(dest, orig, powrot_iso, "15:00")
        if not gt or not gp:
            return None
        wynik = {"gt": gt, "gp": gp, "t_arr": f"{wylot_iso} 11:30", "p_dep": f"{powrot_iso} 16:30", "live": True}
        cache[ck] = {"ts": time.time(), "dane": wynik}
        _zapisz_cache(cache)
        return wynik
    except Exception:
        return None
