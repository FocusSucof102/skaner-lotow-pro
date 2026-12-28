import os, json, time
from datetime import datetime, timedelta
import requests
from config import API_URL
from api_client import pobierz_aktywny_klucz
from geo_data import TRASY_LADOWE_WRO
from logistics_check import audyt_podrozy

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUND_CACHE = os.path.join(BASE_DIR, "baza_ladowe.json")

CELE_TRANSIT = {
    "PRAG": ("Wrocław Główny, Poland", "Praha hlavní nádraží, Wilsonova, Praha 1, Czechia", "Wrocław, Dworzec Autobusowy, Sucha 1, Poland", "ÚAN Florenc, Křižíkova 2110/2b, 186 00 Praha 8, Czechia"),
    "DREZN": ("Wrocław Główny, Poland", "Dresden Hauptbahnhof, Wiener Platz 4, Dresden, Germany", "Wrocław, Dworzec Autobusowy, Sucha 1, Poland", "Dresden Hauptbahnhof, Bayrische Straße, Dresden, Germany"),
    "BERLIN": ("Wrocław Główny, Poland", "Berlin Hauptbahnhof, Europaplatz 1, Berlin, Germany", "Wrocław, Dworzec Autobusowy, Sucha 1, Poland", "Berlin Alexanderplatz, Berlin, Germany"),
    "WIED": ("Wrocław Główny, Poland", "Wien Hauptbahnhof, Am Hauptbahnhof 1, Wien, Austria", "Wrocław, Dworzec Autobusowy, Sucha 1, Poland", "Wien Hauptbahnhof, Wiedner Gürtel, Wien, Austria"),
    "BUDAP": ("Wrocław Główny, Poland", "Budapest-Nyugati, Teréz körút 55, Budapest, Hungary", "Wrocław, Dworzec Autobusowy, Sucha 1, Poland", "Budapest Népliget, Üllői út 131, Budapest, Hungary"),
}

# Realne taryfy bazowe 2-str. (z oplata serwisowa) dla danego miasta i srodka transportu
TARYFY_REALNE_2STR = {
    ("PRAG", True): 172, ("PRAG", False): 235,
    ("DREZN", True): 178, ("DREZN", False): 210,
    ("BERLIN", True): 195, ("BERLIN", False): 275,
    ("WIED", True): 345, ("WIED", False): 320,
    ("BUDAP", True): 330, ("BUDAP", False): 370,
}

def _wczytaj_cache():
    """Dokumentacja funkcji _wczytaj_cache."""
    if os.path.exists(GROUND_CACHE):
        try: return json.load(open(GROUND_CACHE, encoding="utf-8"))
        except Exception: pass
    return {}

def _zapisz_cache(d):
    """Dokumentacja funkcji _zapisz_cache."""
    try:
        open(GROUND_CACHE + ".tmp", "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False))
        os.replace(GROUND_CACHE + ".tmp", GROUND_CACHE)
    except Exception: pass

def pobierz_z_cache_ladowe(klucz_miasta, czy_bus, wylot_iso, powrot_iso):
    """Dokumentacja funkcji pobierz_z_cache_ladowe."""
    cache = _wczytaj_cache()
    ck = f"SERP3_{'BUS' if czy_bus else 'TRN'}_{klucz_miasta}_{wylot_iso}_{powrot_iso}"
    return cache.get(ck, {}).get("dane")

def pobierz_flixbus_live(klucz_miasta, wylot_iso, powrot_iso):
    """Dokumentacja funkcji pobierz_flixbus_live."""
    return pobierz_z_cache_ladowe(klucz_miasta, True, wylot_iso, powrot_iso)

def pobierz_pociag_live(klucz_miasta, wylot_iso, powrot_iso):
    """Dokumentacja funkcji pobierz_pociag_live."""
    return pobierz_z_cache_ladowe(klucz_miasta, False, wylot_iso, powrot_iso)

def dociagnij_rozklad_ladowy_serpapi(cel_opis, wylot_iso, powrot_iso, wymus_odswiezenie=True):
    """Pobiera prawdziwy rozklad jazdy (autobus vs pociag) przez SerpApi Google Maps Transit i przelicza wszystkie dane."""
    import re as _re
    s = str(cel_opis or "").upper()
    miasto_czyste = str(cel_opis or "").split("—")[0].split("(")[0].strip()
    city_slug = _re.sub(r"[^A-Z0-9]+", "_", miasto_czyste.upper()).strip("_") or "MIASTO"
    kl = next((k for k in CELE_TRANSIT if k in s), city_slug)
    czy_bus = ("AUTOBUS" in s or "FLIX" in s)
    cache = _wczytaj_cache()
    ck = f"SERP3_{'BUS' if czy_bus else 'TRN'}_{kl}_{wylot_iso}_{powrot_iso}"
    if not wymus_odswiezenie and ck in cache and cache[ck].get("dane") and (time.time() - float(cache[ck].get("ts", 0))) < 604800:
        return cache[ck]["dane"]

    tr_bazowa = next((t for t in TRASY_LADOWE_WRO if kl in t[0].upper() and (("autobus" in t[0].lower()) == czy_bus)), None)
    cena_realna = TARYFY_REALNE_2STR.get((kl, czy_bus), int(tr_bazowa[3]) if tr_bazowa else (220 if czy_bus else 260))
    dest_m = tr_bazowa[7] if tr_bazowa else miasto_czyste

    if kl in CELE_TRANSIT:
        st_p, cel_p, st_b, cel_b = CELE_TRANSIT[kl]
    else:
        st_p, cel_p = "Wrocław Główny, Poland", f"{miasto_czyste} Central Station, City Center"
        st_b, cel_b = "Wrocław, Dworzec Autobusowy, Sucha 1, Poland", f"{miasto_czyste} City Center Bus Stop, Old Town" 
    orig = st_b if czy_bus else st_p
    dest = cel_b if czy_bus else cel_p
    klucz_api = pobierz_aktywny_klucz()

    def _zapytaj_kierunek(o_pt, d_pt, dt_iso, godz_h):
        dt_start = datetime.strptime(f"{dt_iso} {godz_h}", "%Y-%m-%d %H:%M")
        ts = int(dt_start.timestamp())
        params = {
            "engine": "google_maps_directions",
            "start_addr": o_pt, "end_addr": d_pt,
            "travel_mode": 3,
            "transit_mode": "bus" if czy_bus else "rail",
            "departure_time": ts,
            "hl": "pl", "api_key": klucz_api
        }
        r = requests.get(API_URL, params=params, timeout=20).json()
        try: open(os.path.join(BASE_DIR, "last_ground_raw.json"), "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=2))
        except Exception: pass
        trasy = r.get("directions") or []
        if not trasy:
            return None
        # Filtrujemy trasy zgodne ze srodkiem transportu (bez pociagow dla autobusu i odwrotnie)
        pasujace = []
        for t in trasy:
            txt_t = json.dumps(t, ensure_ascii=False).lower()
            if czy_bus and ("flixbus" in txt_t or "autobus" in txt_t or "bus" in txt_t):
                pasujace.append(t)
            elif not czy_bus and ("pkp" in txt_t or "kolej" in txt_t or "pociąg" in txt_t or "ec" in txt_t or "ic" in txt_t or "rail" in txt_t):
                pasujace.append(t)
        bezp = [t for t in (pasujace or trasy) if len([k for k in (t.get("trips") or t.get("steps") or []) if k.get("transit_details") or k.get("travel_mode") == "TRANSIT"]) == 1]
        if not bezp:
            return None
        t0 = sorted(bezp, key=lambda x: int(x.get("duration") or 999999))[0]
        dur_sec = int(t0.get("duration") or 15600)
        czas_txt = t0.get("formatted_duration") or f"{dur_sec//3600}h {(dur_sec%3600)//60:02d}m"
        kroki = t0.get("trips") or t0.get("steps") or []
        linie = []
        for kr in kroki:
            td = kr.get("transit_details") or kr
            ag = (td.get("service_provider") or {}).get("name") or td.get("title") or ""
            if ag and "pieszo" not in ag.lower() and ag not in linie:
                linie.append(ag)
        op_linie = " + ".join(linie[:3]) if linie else ("FlixBus" if czy_bus else "PKP / Koleje")
        kroki_tr = [k.get("transit_details") or k for k in kroki if (k.get("transit_details") or k.get("travel_mode") == "TRANSIT")]
        pierwszy_tr = kroki_tr[0] if kroki_tr else {}
        ostatni_tr = kroki_tr[-1] if kroki_tr else {}
        dep_t = (pierwszy_tr.get("departure_time") or t0.get("departure_time") or {}).get("text") or godz_h
        arr_raw = (ostatni_tr.get("arrival_time") or t0.get("arrival_time") or {}).get("text") or ""
        try:
            h_dep_clean = dep_t.strip().zfill(5)[:5]
            dt_dep_real = datetime.strptime(f"{dt_iso} {h_dep_clean}", "%Y-%m-%d %H:%M")
        except Exception:
            dt_dep_real = dt_start
            h_dep_clean = godz_h
        if arr_raw and len(arr_raw.strip()) >= 4:
            h_arr_clean = arr_raw.strip().zfill(5)[:5]
            dt_arr_real = datetime.strptime(f"{dt_iso} {h_arr_clean}", "%Y-%m-%d %H:%M")
            if dt_arr_real < dt_dep_real:
                dt_arr_real += timedelta(days=1)
        else:
            dt_arr_real = dt_dep_real + timedelta(seconds=dur_sec)
        arr_t = dt_arr_real.strftime("%H:%M")
        plus_d = " (+1d)" if dt_arr_real.date() > dt_dep_real.date() else ""
        alt_list = []
        for t_alt in (pasujace or trasy)[1:3]:
            kr_a = [k.get("transit_details") or k for k in (t_alt.get("trips") or t_alt.get("steps") or []) if (k.get("transit_details") or k.get("travel_mode") == "TRANSIT")]
            if kr_a:
                d_a = (kr_a[0].get("departure_time") or {}).get("text") or ""
                a_a = (kr_a[-1].get("arrival_time") or {}).get("text") or ""
                if d_a and a_a: alt_list.append(f"{d_a[:5]}➔{a_a[:5]}")
        alt_txt = (" | Alt: " + ", ".join(alt_list)) if alt_list else ""
        opis = f"{h_dep_clean} ➔ {arr_t[:5]}{plus_d} ({op_linie}, {czas_txt}){alt_txt}" 
        return opis, dt_dep_real.strftime("%Y-%m-%d %H:%M"), dt_arr_real.strftime("%Y-%m-%d %H:%M")

    try:
        res1 = _zapytaj_kierunek(orig, dest, wylot_iso, "05:45")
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
            "cena": cena_realna,
            "gt": gt,
            "gp": gp,
            "t_arr": t_arr1,
            "p_dep": p_dep2,
            "pobyt_h": max(1, pobyt_min // 60),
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
