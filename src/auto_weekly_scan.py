"""
Moduł: auto_weekly_scan.py
Opis: Skrypt uruchamiany automatycznie raz w tygodniu przez GitHub Actions.
      Skanuje kolejne przerwy wolne (pilnując, aby nigdy nie naruszyć rezerwy ręcznej 90 kredytów),
      zapisuje statyczny raport HTML w docs/index.html (dla GitHub Pages) oraz wysyła alert na Telegrama.
"""
import os
import sys
import json
import time
from datetime import datetime
import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import API_URL, CACHE_FILE, HTML_OUTPUT, REZERWA_RECZNA_MIN
from geo_data import DYSTANS_OD_WRO, FLAGI, TRANSFERY_MIASTA, generuj_herb_svg
from calendar_sync import generuj_okna
from api_client import pobierz_saldo_tokenow, pobierz_aktywny_klucz, link_przewoznika
from telegram_bot import wyslij_powiadomienie_telegram


def uruchom_automat_tygodniowy():
    saldo = pobierz_saldo_tokenow()
    print(f"[AutoScan] Start. Dostępne kredyty: {saldo['pozostalo']}, pula dla automatu: {saldo['pula_automat']}")

    # Maksymalnie 40 zapytań na tydzień, ale nigdy nie schodzimy poniżej rezerwy ręcznej (90)
    limit_teraz = min(40, saldo["pula_automat"])
    if limit_teraz <= 0:
        print("[AutoScan] Osiągnięto próg rezerwy ręcznej (90 kredytów). Przerywam automat.")
        wyslij_powiadomienie_telegram([], saldo)
        return

    wd, wc, _, _ = generuj_okna(["ALL"])
    zadania = [(w, p, gw, gp, et, 450, "DLUGIE") for w, p, gw, gp, et in wd]
    cache = json.load(open(CACHE_FILE, encoding="utf-8")) if os.path.exists(CACHE_FILE) else {}
    ts, wyniki, zuzyto_teraz = time.time(), [], 0

    for w, pw, gw, gp, et, lmax, typ in zadania:
        kc = f"WRO_{w}_{pw}_{gw}_{gp}_1_v5"
        if kc in cache and (ts - cache[kc]["ts"]) < 604800:
            zap = cache[kc]["oferty"]
        else:
            if zuzyto_teraz >= limit_teraz:
                break
            zuzyto_teraz += 1
            params = {
                "engine": "google_travel_explore", "departure_id": "WRO",
                "arrival_area_id": "/m/02j9z", "outbound_date": w, "return_date": pw,
                "stops": 1, "currency": "PLN", "hl": "pl", "api_key": pobierz_aktywny_klucz()
            }
            if gw: params["outbound_times"] = gw
            if gp: params["return_times"] = gp
            try:
                resp = requests.get(API_URL, params=params, timeout=25).json()
                zap = [
                    {
                        "kod": it.get("destination_airport", {}).get("code", ""),
                        "miasto": it.get("name", "?"), "kraj": it.get("country", ""),
                        "cena": it.get("flight_price"), "linia": it.get("airline", "?")
                    }
                    for it in (resp.get("destinations") or []) if it.get("flight_price") is not None
                ]
                cache[kc] = {"ts": ts, "oferty": zap}
            except Exception:
                zap = []

        for it in zap:
            if it["cena"] <= lmax:
                _, _, t_koszt, _ = TRANSFERY_MIASTA.get(it["kod"], (15, 25, 45, []))
                fl = next((v for k, v in FLAGI.items() if k in f"{it.get('kraj','')} {it['miasto']}".lower()), "🌍")
                wyniki.append({
                    "start": "WRO", "flaga": fl, "cel": f"{it['kod']} {it['miasto']}".strip(),
                    "wylot": w, "powrot": pw, "et": et, "cena": it["cena"],
                    "razem": it["cena"] + t_koszt, "linia": it["linia"],
                    "link": link_przewoznika(it["linia"], "WRO", it["kod"] or it["miasto"], w, pw)
                })

    json.dump(cache, open(CACHE_FILE, "w", encoding="utf-8"), ensure_ascii=False)
    wyniki.sort(key=lambda x: x["razem"])

    # Generowanie statycznej strony dla GitHub Pages (docs/index.html)
    wiersze = "".join([
        f"<tr><td>{generuj_herb_svg('WRO')}<b>WRO</b></td><td>{o['flaga']} {o['cel']}</td>"
        f"<td>{o['wylot']} / {o['powrot']}</td><td><b>{o['razem']} zł</b> ({o['cena']} zł)</td>"
        f"<td>{o['linia']}</td><td><a href='{o['link']}' target='_blank'>Kup ↗</a></td></tr>"
        for o in wyniki[:50]
    ])
    html = f"""<!DOCTYPE html><html lang='pl'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
    <title>Raport Lotów - Zmiana A</title><style>body{{background:#05070a;color:#e0f7fa;font-family:system-ui;margin:12px}}
    table{{width:100%;border-collapse:collapse;font-size:0.85rem}}th,td{{padding:8px;border-bottom:1px solid #1e293b;text-align:left}}
    a{{background:#00b4d8;color:#000;padding:4px 8px;border-radius:5px;text-decoration:none;font-weight:bold}}</style></head>
    <body><h2>✈️ Cotygodniowy Raport Okazji (Zmiana A)</h2><p>Aktualizacja: {datetime.now().strftime('%Y-%m-%d %H:%M')} UTC | Znaleziono: {len(wyniki)}</p>
    <div style='overflow-x:auto'><table><tr><th>Z</th><th>DO</th><th>TERMIN</th><th>RAZEM (BILET)</th><th>LINIA</th><th>LINK</th></tr>{wiersze}</table></div></body></html>"""
    os.makedirs(os.path.dirname(HTML_OUTPUT), exist_ok=True)
    open(HTML_OUTPUT, "w", encoding="utf-8").write(html)

    wyslij_powiadomienie_telegram(wyniki, pobierz_saldo_tokenow())


if __name__ == "__main__":
    uruchom_automat_tygodniowy()
