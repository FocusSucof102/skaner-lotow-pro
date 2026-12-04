"""
Moduł: auto_weekly_scan.py
Opis: Automatyczny skaner tygodniowy (GitHub Actions).
      Pilnuje twardego progu rezerwy ręcznej (90 kredytów). W przypadku wyczerpania
      puli automatu przechodzi w Tryb Awaryjny: zawsze dołącza aktualne połączenia
      kolejowo-autobusowe z Wrocławia (0 tokenów) oraz ostatnie loty z cache (z ostrzeżeniem).
"""
import os, sys, json, time
from datetime import datetime
import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import API_URL, CACHE_FILE, HTML_OUTPUT
from geo_data import FLAGI, TRANSFERY_MIASTA, TRASY_LADOWE_WRO, generuj_herb_svg
from calendar_sync import generuj_okna
from api_client import pobierz_saldo_tokenow, pobierz_aktywny_klucz, link_przewoznika
from telegram_bot import wyslij_powiadomienie_telegram


def uruchom_automat_tygodniowy():
    saldo = pobierz_saldo_tokenow()
    cel_cmd = (os.environ.get("SCAN_TARGET") or "ALL").strip()
    czy_reczny = (os.environ.get("SCAN_SOURCE") == "TELEGRAM")
    # Przy wywołaniu ręcznym /skan z Telegrama korzystamy z rezerwy ręcznej (max 15 zapytań naraz)
    limit_teraz = min(15, saldo["pozostalo"]) if czy_reczny else min(40, saldo["pula_automat"])
    tryb_awaryjny = (limit_teraz <= 0)

    wd, _, _, _ = generuj_okna(["ALL"])
    zadania = [(w, p, gw, gp, et, 450) for w, p, gw, gp, et in wd]
    cache = json.load(open(CACHE_FILE, encoding="utf-8")) if os.path.exists(CACHE_FILE) else {}
    ts, wyniki, zuzyto_teraz = time.time(), [], 0

    for w, pw, gw, gp, et, lmax in zadania:
        kc_list = [f"WRO_{w}_{pw}_{gw}_{gp}_1_v5", f"WRO_{w}_{pw}_{gw}_{gp}_1_v4", f"WRO_{w}_{pw}_{gw}_{gp}_1_v3"]
        znaleziony_kc = next((k for k in kc_list if k in cache), None)

        if znaleziony_kc and (tryb_awaryjny or (ts - cache[znaleziony_kc]["ts"]) < 604800):
            zap = cache[znaleziony_kc]["oferty"]
            czy_arch = tryb_awaryjny
        elif not tryb_awaryjny and zuzyto_teraz < limit_teraz:
            zuzyto_teraz += 1
            czy_arch = False
            params = {
                "engine": "google_travel_explore", "departure_id": "WRO",
                "arrival_area_id": "/m/02j9z", "outbound_date": w, "return_date": pw,
                "stops": 1, "currency": "PLN", "hl": "pl", "api_key": pobierz_aktywny_klucz()
            }
            if gw: params["outbound_times"] = gw
            if gp: params["return_times"] = gp
            try:
                resp = requests.get(API_URL, params=params, timeout=25).json()
                zap = []
                for it in (resp.get("destinations") or []):
                    if it.get("flight_price") is None: continue
                    kod = it.get("destination_airport", {}).get("code", "")
                    miasto = it.get("name", "?")
                    kraj = it.get("country", "")
                    if cel_cmd.lower() == "all" or cel_cmd.lower() in f"{kod} {miasto} {kraj}".lower():
                        zap.append({"kod": kod, "miasto": miasto, "kraj": kraj, "cena": it.get("flight_price"), "linia": it.get("airline", "?")})
                cache[kc_list[0]] = {"ts": ts, "oferty": zap}
            except Exception:
                zap = []
        else:
            continue

        for it in zap:
            if it["cena"] <= lmax:
                _, _, t_koszt, _ = TRANSFERY_MIASTA.get(it["kod"], (15, 25, 45, []))
                fl = next((v for k, v in FLAGI.items() if k in f"{it.get('kraj','')} {it['miasto']}".lower()), "🌍")
                wyniki.append({
                    "start": "WRO", "flaga": fl, "cel": f"{it['kod']} {it['miasto']}".strip(),
                    "wylot": w, "powrot": pw, "et": et, "cena": it["cena"],
                    "razem": it["cena"] + t_koszt, "linia": it["linia"], "arch": czy_arch,
                    "link": link_przewoznika(it["linia"], "WRO", it["kod"] or it["miasto"], w, pw)
                })

    # Zawsze dodajemy 6 najbliższych propozycji Pociąg / Autobus z Wrocławia (0 tokenów)
    for w, pw, _, _, _ in wd[:2]:
        for cel_l, fl_l, czas_l, koszt_l, opis_l, link_l, _, _ in TRASY_LADOWE_WRO if (cel_cmd.lower()=="all" or cel_cmd.lower() in cel_l.lower()):
            przew = opis_l.split("(")[0].strip()
            wyniki.append({
                "start": "WRO", "flaga": fl_l, "cel": cel_l, "wylot": w, "powrot": pw,
                "et": f"{przew} (~{czas_l}h)", "cena": koszt_l, "razem": koszt_l,
                "linia": przew, "arch": False, "link": link_l
            })

    json.dump(cache, open(CACHE_FILE, "w", encoding="utf-8"), ensure_ascii=False)
    wyniki.sort(key=lambda x: x["razem"])

    baner_awaryjny = (
        "<div style='background:#ffd16622;border:1px solid #ffd166;color:#ffd166;padding:10px;border-radius:8px;margin-bottom:12px'>"
        "⚠️ <b>Tryb Awaryjny (osiągnięto rezerwę 90 tokenów):</b> Poniżej aktualne połączenia Pociąg/Autobus (0 tokenów) oraz ostatnie zapisane loty z pamięci (sprawdź aktualną cenę u przewoźnika).</div>"
    ) if tryb_awaryjny else ""

    lista_tr = []
    for o in wyniki[:50]:
        badge = " <span style='color:#ffd166;font-size:0.72rem'>(🕒 archiwalne)</span>" if o.get("arch") else ""
        lista_tr.append(f"<tr><td>{generuj_herb_svg('WRO')}<b>WRO</b></td><td>{o['flaga']} {o['cel']}{badge}</td><td>{o['wylot']} / {o['powrot']}</td><td><b>{o['razem']} zł</b> ({o['cena']} zł)</td><td>{o['linia']}</td><td><a href='{o['link']}' target='_blank'>Kup ↗</a></td></tr>")
    wiersze = "".join(lista_tr)
    html = f"""<!DOCTYPE html><html lang='pl'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
    <title>Raport Podróży - Zmiana A</title><style>body{{background:#05070a;color:#e0f7fa;font-family:system-ui;margin:12px}}
    table{{width:100%;border-collapse:collapse;font-size:0.85rem}}th,td{{padding:8px;border-bottom:1px solid #1e293b;text-align:left}}
    a{{background:#00b4d8;color:#000;padding:4px 8px;border-radius:5px;text-decoration:none;font-weight:bold}}</style></head>
    <body><h2>✈️🚆 Cotygodniowy Raport Okazji (Zmiana A)</h2><p>Aktualizacja: {datetime.now().strftime('%Y-%m-%d %H:%M')} UTC | Pozycji: {len(wyniki)}</p>
    {baner_awaryjny}<div style='overflow-x:auto'><table><tr><th>Z</th><th>DO</th><th>TERMIN</th><th>RAZEM (BILET)</th><th>PRZEWOŹNIK</th><th>LINK</th></tr>{wiersze}</table></div></body></html>"""
    os.makedirs(os.path.dirname(HTML_OUTPUT), exist_ok=True)
    open(HTML_OUTPUT, "w", encoding="utf-8").write(html)

    wyslij_powiadomienie_telegram(wyniki, pobierz_saldo_tokenow())


if __name__ == "__main__":
    uruchom_automat_tygodniowy()
