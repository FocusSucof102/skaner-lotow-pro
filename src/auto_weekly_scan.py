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
    limit_teraz = min(15, saldo["pozostalo"]) if czy_reczny else min(40, saldo["pula_automat"])
    tryb_awaryjny = (limit_teraz <= 0)

    wd, _, _, _ = generuj_okna(["ALL"])
    cache = json.load(open(CACHE_FILE, encoding="utf-8")) if os.path.exists(CACHE_FILE) else {}
    ts, wyniki, zuzyto = time.time(), [], 0

    for w, pw, gw, gp, et in wd:
        kc = f"WRO_{w}_{pw}_{gw}_{gp}_1_v5"
        if kc in cache and (tryb_awaryjny or (ts - cache[kc]["ts"]) < 604800):
            zap, czy_arch = cache[kc]["oferty"], tryb_awaryjny
        elif not tryb_awaryjny and zuzyto < limit_teraz:
            zuzyto += 1
            czy_arch = False
            params = {"engine": "google_travel_explore", "departure_id": "WRO", "arrival_area_id": "/m/02j9z", "outbound_date": w, "return_date": pw, "stops": 1, "currency": "PLN", "hl": "pl", "api_key": pobierz_aktywny_klucz()}
            if gw: params["outbound_times"] = gw
            if gp: params["return_times"] = gp
            try:
                resp = requests.get(API_URL, params=params, timeout=25).json()
                zap = [{"kod": it.get("destination_airport", {}).get("code", ""), "miasto": it.get("name", "?"), "kraj": it.get("country", ""), "cena": it.get("flight_price"), "linia": it.get("airline", "?")} for it in (resp.get("destinations") or []) if it.get("flight_price") is not None]
                cache[kc] = {"ts": ts, "oferty": zap}
            except Exception:
                zap = []
        else:
            zap, czy_arch = [], False

        for it in zap:
            if cel_cmd.lower() != "all" and cel_cmd.lower() not in f"{it['kod']} {it['miasto']} {it.get('kraj','')}".lower():
                continue
            if it["cena"] <= 450:
                _, _, t_koszt, _ = TRANSFERY_MIASTA.get(it["kod"], (15, 25, 45, []))
                fl = next((v for k, v in FLAGI.items() if k in f"{it.get('kraj','')} {it['miasto']}".lower()), "🌍")
                wyniki.append({"start": "WRO", "flaga": fl, "cel": f"{it['kod']} {it['miasto']}".strip(), "wylot": w, "powrot": pw, "et": et, "cena": it["cena"], "razem": it["cena"] + t_koszt, "linia": it["linia"], "arch": czy_arch, "link": link_przewoznika(it["linia"], "WRO", it["kod"] or it["miasto"], w, pw)})

    for w, pw, _, _, _ in wd[:2]:
        for item_l in TRASY_LADOWE_WRO:
            cel_l, fl_l, czas_l, koszt_l, opis_l, link_l = item_l[:6]
            if cel_cmd.lower() != "all" and cel_cmd.lower() not in cel_l.lower():
                continue
            przew = opis_l.split("(")[0].strip()
            wyniki.append({"start": "WRO", "flaga": fl_l, "cel": cel_l, "wylot": w, "powrot": pw, "et": f"{przew} (~{czas_l}h)", "cena": koszt_l, "razem": koszt_l, "linia": przew, "arch": False, "link": link_l})

    json.dump(cache, open(CACHE_FILE, "w", encoding="utf-8"), ensure_ascii=False)
    wyniki.sort(key=lambda x: x["razem"])
    wiersze = "".join([f"<tr><td>{generuj_herb_svg('WRO')}<b>WRO</b></td><td>{o['flaga']} {o['cel']}</td><td>{o['wylot']} / {o['powrot']}</td><td><b>{o['razem']} zł</b></td><td>{o['linia']}</td><td><a href='{o['link']}' target='_blank'>Kup ↗</a></td></tr>" for o in wyniki[:50]])
    html = f"<!DOCTYPE html><html lang='pl'><head><meta charset='UTF-8'><title>Raport Podróży</title><style>body{{background:#05070a;color:#e0f7fa;font-family:system-ui;margin:12px}}table{{width:100%;border-collapse:collapse}}th,td{{padding:8px;border-bottom:1px solid #1e293b}}a{{color:#00b4d8}}</style></head><body><h2>✈️🚆 Raport Okazji ({datetime.now().strftime('%Y-%m-%d %H:%M')})</h2><table><tr><th>Z</th><th>DO</th><th>TERMIN</th><th>RAZEM</th><th>LINIA</th><th>LINK</th></tr>{wiersze}</table></body></html>"
    os.makedirs(os.path.dirname(HTML_OUTPUT), exist_ok=True)
    open(HTML_OUTPUT, "w", encoding="utf-8").write(html)
    wyslij_powiadomienie_telegram(wyniki, pobierz_saldo_tokenow())


if __name__ == "__main__":
    uruchom_automat_tygodniowy()
