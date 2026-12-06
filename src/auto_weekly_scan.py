import os, sys, json, time
from datetime import datetime
import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import API_URL, CACHE_FILE, HTML_OUTPUT
from geo_data import FLAGI, TRANSFERY_MIASTA, TRASY_LADOWE_WRO, generuj_herb_svg
from calendar_sync import generuj_okna
from api_client import pobierz_saldo_tokenow, wczytaj_bezpieczny_cache, zapisz_bezpieczny_cache, pobierz_aktywny_klucz, link_przewoznika
from telegram_bot import wyslij_powiadomienie_telegram


def uruchom_automat_tygodniowy():
    saldo = pobierz_saldo_tokenow()
    cel_cmd = (os.environ.get("SCAN_TARGET") or "ALL").strip()
    czy_reczny = (os.environ.get("SCAN_SOURCE") == "TELEGRAM")
    limit_teraz = min(15, saldo["pozostalo"]) if czy_reczny else min(40, saldo["pula_automat"])
    tryb_awaryjny = (limit_teraz <= 0)

    wd, _, _, _ = generuj_okna(["ALL"])
    cache = wczytaj_bezpieczny_cache(CACHE_FILE)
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
            wyniki.append({"start": "WRO", "kod": "BUS", "flaga": fl_l, "cel": cel_l, "wylot": w, "powrot": pw, "et": f"{przew} (~{czas_l}h)", "cena": koszt_l, "razem": koszt_l, "linia": przew, "arch": False, "link": link_l})

    zapisz_bezpieczny_cache(CACHE_FILE, cache)
    wyniki.sort(key=lambda x: x["razem"])
    karty = "".join([f"<div class='card' data-typ='{'BUS' if o.get('kod')=='BUS' else 'LOT'}' data-q='{(o['cel']+' '+o['linia']).lower()}'><div class='top'><b>{generuj_herb_svg('WRO')} WRO ➔ {o['flaga']} {o['cel']}</b><span class='price'>{o['razem']} zł</span></div><div class='mid'>📅 {o['wylot']} ➔ {o['powrot']} ({o['et']})</div><div class='bot'><span>🏢 {o['linia']} • bilet {o['cena']} zł</span><a class='btn' href='{o['link']}' target='_blank' rel='noopener noreferrer'>Kup / Rozkład ↗</a></div></div>" for o in wyniki[:80]])
    html = f"<!DOCTYPE html><html lang='pl'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1.0'><title>Raport Podróży</title><style>body{{background:#0d1117;color:#e6edf3;font-family:system-ui,-apple-system,sans-serif;padding:12px;max-width:680px;margin:auto}}h2{{font-size:1.15rem;margin:4px 0 10px}}.bar{{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:10px}}.pill{{background:#161b22;border:1px solid #30363d;color:#e6edf3;padding:7px 11px;border-radius:16px;font-size:.82rem;cursor:pointer}}.pill.act{{background:#1f6feb;border-color:#58a6ff;font-weight:700}}input{{width:100%;box-sizing:border-box;background:#161b22;border:1px solid #30363d;color:#fff;padding:9px 12px;border-radius:10px;font-size:.92rem;margin-bottom:10px}}.card{{background:#161b22;border:1px solid #30363d;border-radius:12px;padding:12px;margin-bottom:10px}}.top{{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:1rem}}.price{{background:#1b4332;color:#74c69d;padding:4px 9px;border-radius:8px;font-weight:800;white-space:nowrap}}.mid{{color:#9ba1a6;font-size:.86rem;margin:6px 0}}.bot{{display:flex;justify-content:space-between;align-items:center;font-size:.82rem;color:#8b949e;gap:8px}}.btn{{background:#238636;color:#fff;text-decoration:none;padding:6px 11px;border-radius:8px;font-weight:700;white-space:nowrap}}</style></head><body><h2>✈️ Raport Okazji ({datetime.now().strftime('%d.%m.%Y %H:%M')})</h2><div class='bar'><button class='pill act' onclick=\"flt('ALL',this)\">📋 Wszystkie ({len(wyniki[:80])})</button><button class='pill' onclick=\"flt('LOT',this)\">✈️ Tylko Loty</button><button class='pill' onclick=\"flt('BUS',this)\">🚆 Pociągi i Autobusy</button></div><input id='q' placeholder='🔍 Szukaj miasta, kraju lub linii...' oninput='srch()'><div id='list'>{karty}</div><script>let cur='ALL';function flt(t,b){{cur=t;document.querySelectorAll('.pill').forEach(x=>x.classList.remove('act'));b.classList.add('act');srch();}}function srch(){{let v=document.getElementById('q').value.toLowerCase();document.querySelectorAll('.card').forEach(c=>{{let okT=(cur==='ALL'||c.dataset.typ===cur);let okQ=(!v||c.dataset.q.includes(v));c.style.display=(okT&&okQ)?'block':'none';}});}}</script></body></html>"
    os.makedirs(os.path.dirname(HTML_OUTPUT), exist_ok=True)
    open(HTML_OUTPUT, "w", encoding="utf-8").write(html)
    wyslij_powiadomienie_telegram(wyniki, pobierz_saldo_tokenow())


if __name__ == "__main__":
    uruchom_automat_tygodniowy()
