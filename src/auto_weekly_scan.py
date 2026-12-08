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

    stop_f = '/data/data/com.termux/files/home/loty_pro/STOP_TG_SCAN'
    if os.path.exists(stop_f): os.remove(stop_f)
    for w, pw, gw, gp, et in wd:
        if os.path.exists(stop_f): break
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
    import web_app, ui_template
    web_app.wykonaj_skan({"lotniska":["WRO"],"miesiace":["ALL"],"tryb":"3","max_w":450,"max_cb":250,"max_r":180,"stops":1,"cel":cel_cmd,"samoloty":True,"pociagi":True,"autobusy":True,"ladowe":True})
    strona = next((v for v in vars(ui_template).values() if isinstance(v, str) and "<!DOCTYPE html>" in v), "")
    css_blok = strona.split("<style>")[1].split("</style>")[0] if "<style>" in strona else ""
    nagl = f"<div style='background:#161b22;border:1px solid #30363d;border-radius:12px;padding:12px;margin-bottom:12px'><h2 style='margin:0 0 6px;font-size:1.1rem'>✈️ Raport Podróży z Chmury ({datetime.now().strftime('%d.%m.%Y %H:%M')})</h2><div style='color:#8b949e;font-size:0.84rem'>{web_app.STAN['postep']}</div></div>"
    pasek = "<div id='tabBar' style='display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px'><button class='pill active' onclick=\"filtrujSekcje('ALL',this)\">Wszystkie</button><button class='pill' onclick=\"filtrujSekcje('DLUGIE',this)\">✈️ Wyjazd 3-4 dni</button><button class='pill' onclick=\"filtrujSekcje('CB',this)\">⚡ City Break</button><button class='pill' onclick=\"filtrujSekcje('ROBOCZE',this)\">🔥 Dni Robocze</button><button class='pill' onclick=\"filtrujSekcje('WAK',this)\">🌴 Urlop (6-14d)</button><select onchange='sortujKarty(this.value)' style='width:auto;margin:0;padding:5px 8px;font-size:0.75rem;border-radius:14px'><option value='cena'>💰 Sortuj: Najtańsze</option><option value='data'>📅 Sortuj: Najbliższe datą</option><option value='miasto'>🌍 Sortuj: Miasto A-Z</option><option value='pobyt'>⏳ Najdłuższy pobyt (1/okres)</option></select></div>"
    skrypt = "<script>window.toggleDet=function(id){let el=document.getElementById('det_'+id);if(el)el.style.display=el.style.display==='none'?'block':'none';};window.pobierzICS=function(t,s,e,o){let a=document.createElement('a');a.href='data:text/calendar;charset=utf-8,'+encodeURIComponent('BEGIN:VCALENDAR\r\nVERSION:2.0\r\nBEGIN:VEVENT\r\nDTSTART;VALUE=DATE:'+s.replace(/-/g,'')+'\r\nDTEND;VALUE=DATE:'+e.replace(/-/g,'')+'\r\nSUMMARY:'+t+'\r\nDESCRIPTION:'+o+'\r\nEND:VEVENT\r\nEND:VCALENDAR');a.download='wyjazd_'+s+'.ics';a.click();};window.filtrujSekcje=function(k,b){document.querySelectorAll('#tabBar .pill').forEach(x=>x.classList.remove('active'));if(b)b.classList.add('active');document.querySelectorAll('.sekcja-box').forEach(s=>{s.style.display=(k==='ALL'||s.getAttribute('data-sek')===k)?'block':'none';});};window.sortujKarty=function(t){document.querySelectorAll('.sekcja-box').forEach(sec=>{let ks=[...sec.querySelectorAll('.karta')];if(!ks.length)return;let p=ks[0].parentElement;ks.sort((a,b)=>{if(t==='data')return((a.innerText.match(/20\d{2}-\d{2}-\d{2}/)||['9'])[0]).localeCompare((b.innerText.match(/20\d{2}-\d{2}-\d{2}/)||['9'])[0]);if(t==='miasto')return(a.querySelector('b')?.innerText||'').localeCompare(b.querySelector('b')?.innerText||'','pl');return parseInt((a.innerText.match(/(\d+)\s*zł/)||[0,99999])[1])-parseInt((b.innerText.match(/(\d+)\s*zł/)||[0,99999])[1]);});ks.forEach(k=>p.appendChild(k));});};</script>"
    html = f"<!DOCTYPE html><html lang='pl'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1.0'><title>Raport Podróży Pro</title><style>{css_blok}</style></head><body><div class='wrap' style='max-width:720px;margin:auto;padding:10px'>{nagl}{pasek}<div id='wyniki'>{web_app.STAN['html']}</div></div>{skrypt}</body></html>"
    os.makedirs(os.path.dirname(HTML_OUTPUT), exist_ok=True)
    open(HTML_OUTPUT, "w", encoding="utf-8").write(html)
    wyslij_powiadomienie_telegram(wyniki, pobierz_saldo_tokenow())


if __name__ == "__main__":
    uruchom_automat_tygodniowy()
