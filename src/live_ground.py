import os, json, time
from datetime import datetime, timedelta
import requests
from config import API_URL
from api_client import pobierz_aktywny_klucz
from geo_data import TRASY_LADOWE_WRO, generuj_link_ladowy
from logistics_check import audyt_podrozy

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
    ck = f"SERP2_{'BUS' if czy_bus else 'TRN'}_{klucz_miasta}_{wylot_iso}_{powrot_iso}"
    return cache.get(ck, {}).get("dane")

def pobierz_flixbus_live(klucz_miasta, wylot_iso, powrot_iso):
    return pobierz_z_cache_ladowe(klucz_miasta, True, wylot_iso, powrot_iso)

def pobierz_pociag_live(klucz_miasta, wylot_iso, powrot_iso):
    return pobierz_z_cache_ladowe(klucz_miasta, False, wylot_iso, powrot_iso)

def dociagnij_rozklad_ladowy_serpapi(cel_opis, wylot_iso, powrot_iso):
    """Pobiera prawdziwy rozklad jazdy (FlixBus / PKP / KD) przez SerpApi Google Maps Transit i przelicza cala karte."""
    s = str(cel_opis or "").upper()
    kl = next((k for k in CELE_TRANSIT if k in s), "PRAG")
    czy_bus = ("AUTOBUS" in s or "FLIX" in s)
    cache = _wczytaj_cache()
    ck = f"SERP2_{'BUS' if czy_bus else 'TRN'}_{kl}_{wylot_iso}_{powrot_iso}"
    if ck in cache and cache[ck].get("dane"):
        return cache[ck]["dane"]

    tr_bazowa = next((t for t in TRASY_LADOWE_WRO if kl in t[0].upper() and (("autobus" in t[0].lower()) == czy_bus)), TRASY_LADOWE_WRO[0])
    cena_bazowa = int(tr_bazowa[3])
    dest_m = tr_bazowa[7]

    st_p, cel_p, st_b, cel_b = CELE_TRANSIT[kl]
    orig = st_b if czy_bus else st_p
    dest = cel_b if czy_bus else cel_p
    klucz_api = pobierz_aktywny_klucz()

    def _zapytaj_kierunek(o_pt, d_pt, dt_iso, godz_h):
        dt_start = datetime.strptime(f"{dt_iso} {godz_h}", "%Y-%m-%d %H:%M")
        ts = int(dt_start.timestamp())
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
        # Wybieramy najszybsze polaczenie (najmniejszy duration)
        t0 = sorted(trasy, key=lambda x: int(x.get("duration") or 999999))[0]
        dur_sec = int(t0.get("duration") or 16200)
        czas_txt = t0.get("formatted_duration") or f"{dur_sec//3600}h {(dur_sec%3600)//60:02d}m"
        kroki = t0.get("trips") or t0.get("steps") or []
        linie = []
        for kr in kroki:
            td = kr.get("transit_details") or kr
            ag = (td.get("service_provider") or {}).get("name") or td.get("title") or ""
            if ag and "pieszo" not in ag.lower() and ag not in linie:
                linie.append(ag)
        op_linie = " + ".join(linie[:3]) if linie else ("FlixBus" if czy_bus else "PKP / Koleje")
        dep_t = (t0.get("departure_time") or {}).get("text") or godz_h
        try:
            h_dep_clean = dep_t.strip()[:5]
            dt_dep_real = datetime.strptime(f"{dt_iso} {h_dep_clean}", "%Y-%m-%d %H:%M")
        except Exception:
            dt_dep_real = dt_start
            h_dep_clean = godz_h
        dt_arr_real = dt_dep_real + timedelta(seconds=dur_sec)
        arr_t = (t0.get("arrival_time") or {}).get("text") or dt_arr_real.strftime("%H:%M")
        plus_d = " (+1d)" if dt_arr_real.date() > dt_dep_real.date() else ""
        opis = f"{h_dep_clean} ➔ {arr_t[:5]}{plus_d} ({op_linie}, {czas_txt})"
        return opis, dt_dep_real.strftime("%Y-%m-%d %H:%M"), dt_arr_real.strftime("%Y-%m-%d %H:%M")

    try:
        res1 = _zapytaj_kierunek(orig, dest, wylot_iso, "05:50")
        res2 = _zapytaj_kierunek(dest, orig, powrot_iso, "14:30")
        if not res1 or not res2:
            return None
        gt, t_dep1, t_arr1 = res1
        gp, p_dep2, p_arr2 = res2
        dt_a = datetime.strptime(t_arr1, "%Y-%m-%d %H:%M")
        dt_d = datetime.strptime(p_dep2, "%Y-%m-%d %H:%M")
        pobyt_min = max(0, int((dt_d - dt_a).total_seconds() // 60))
        pobyt_txt = f"~{pobyt_min//60}h {pobyt_min%60:02d}m na miejscu ({t_arr1[5:]} ➔ {p_dep2[5:]})"
        _, lk_utr, lk_str = audyt_podrozy(dest_m, dest_m, cel_opis, wylot_iso, powrot_iso, 0, "", False, None, t_arr1, p_dep2)
        wynik = {
            "cena": cena_bazowa,
            "gt": gt,
            "gp": gp,
            "t_arr": t_arr1,
            "p_dep": p_dep2,
            "netto": pobyt_txt,
            "lk_utr": lk_utr,
            "lk_str": lk_str,
            "live": True
        }
        cache[ck] = {"ts": time.time(), "dane": wynik}
        _zapisz_cache(cache)
        return wynik
    except Exception:
        return None
