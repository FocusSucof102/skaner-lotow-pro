from health_guard import audytuj_i_napraw, napraw_wyjatek_w_locie
audytuj_i_napraw(auto_push=True)
from offline_translator import tlumacz_tekst
from deep_translator import MyMemoryTranslator, GoogleTranslator
import urllib.parse, urllib.request
from ui_template import STRONA_GLOWNA
"""
Moduł: web_app.py
Opis: Serwer HTTP i nowoczesny interfejs webowy (Glassmorphism UI).
      Zawiera szybkie zielone przyciski wyboru lotnisk i miesięcy (automatycznie przesuwających
      się wraz z upływem czasu), rozwijane listy szczegółowe, licznik kredytów API na żywo
      oraz pełny audyt przeszkód (święta, bufor po nocce, utrudnienia drogowe/strajki).
"""
import os, sys, json, time, threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from datetime import date, datetime, timedelta
import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config import API_KEY, API_URL, CACHE_FILE, LOCAL_CALENDAR, KIERUNKI_Z_LOTNISKA, BASE_DIR
HISTORIA_FILE = os.path.join(BASE_DIR, 'historia_skanow.json')
from emergency_kit import generuj_info_ratunkowe_kraju
from export_viator_code import check_region_safety
from verify_realism import uruchom_audyt_prawdziwosci
from sightseeing_planner import generuj_plan_zwiedzania_html
from live_ground import pobierz_flixbus_live, pobierz_pociag_live, dociagnij_rozklad_ladowy_serpapi
from geo_data import DYSTANS_OD_WRO, LOTNISKA_LISTA, generuj_herb_svg, logo_przewoznika, FLAGI, DOJAZD_Z_WRO, TRANSFERY_MIASTA, TRASY_LADOWE_WRO, szacuj_nocleg, szacuj_pogode, generuj_link_ladowy
from calendar_sync import generuj_okna, generuj_okna_wakacyjne, wczytaj_zdarzenia, generuj_okna_wakacyjne
from api_client import pobierz_saldo_tokenow, oblicz_budzet_tokenow, oszacuj_koszt_skanu, wczytaj_bezpieczny_cache, zapisz_bezpieczny_cache, pobierz_aktywny_klucz, link_przewoznika, dociagnij_jeden_lot, oblicz_czas_netto_i_powrot
from logistics_check import audyt_podrozy
from travel_assistant import UI_TLUMACZENIA, generuj_panel_asystenta_html

STAN = {
    "szuka": False, "stop": False, "procent": 0,
    "postep": "Gotowy do wyszukiwania.", "wersja_wynikow": 0,
    "html": "<p style='color:#8b949e;text-align:center;padding:20px'>Wybierz opcje powyżej i kliknij <b>Szukaj połączeń</b>.</p>"
}


def zapisz_historie_skanu(p, html_w, ile):
    """Dokumentacja funkcji zapisz_historie_skanu."""
    from datetime import datetime
    lst = json.load(open(HISTORIA_FILE, encoding="utf-8")) if os.path.exists(HISTORIA_FILE) else []
    now = time.time()
    lst = [x for x in lst if isinstance(x, dict) and (now - float(x.get("ts", 0))) < 604800]
    et = f"{datetime.now().strftime('%d.%m %H:%M')} | {','.join(p.get('lotniska') or ['WRO'])} | {(p.get('cel') or 'ALL').strip()} ({ile} ofert)"
    lst.insert(0, {"id": str(int(now * 1000)), "ts": now, "etykieta": et, "html": html_w})
    open(HISTORIA_FILE + ".tmp", "w", encoding="utf-8").write(json.dumps(lst[:5], ensure_ascii=False))
    os.replace(HISTORIA_FILE + ".tmp", HISTORIA_FILE)

def pobierz_liste_historii():
    """Dokumentacja funkcji pobierz_liste_historii."""
    if not os.path.exists(HISTORIA_FILE): return []
    now = time.time()
    return [{"id": x["id"], "etykieta": x["etykieta"]} for x in json.load(open(HISTORIA_FILE, encoding="utf-8")) if (now - float(x.get("ts", 0))) < 604800]


def oblicz_pobyt_ladowy_min(w, pw, godz_tam, godz_pow):
    """Wylicza dokladny czas pobytu na miejscu w minutach na podstawie godzin przyjazdu i odjazdu powrotnego."""
    import re
    from datetime import datetime
    m_przy = re.findall(r"➔\s*(\d{2}:\d{2})", str(godz_tam))
    m_odj = re.findall(r"(\d{2}:\d{2})\s*➔", str(godz_pow))
    if not m_przy or not m_odj:
        dni = (date.fromisoformat(pw) - date.fromisoformat(w)).days
        return max(0, dni * 24 * 60 - 480)
    dt_przy = datetime.strptime(f"{w} {m_przy[0]}", "%Y-%m-%d %H:%M")
    dt_odj = datetime.strptime(f"{pw} {m_odj[0]}", "%Y-%m-%d %H:%M")
    return int((dt_odj - dt_przy).total_seconds() // 60)


def sprawdz_kolizje_terminu(wylot, powrot, mapa_zd):
    """Sprawdza wszystkie dni pomiedzy wylotem a powrotem w Shifterze i Kalendarzu Google."""
    from datetime import timedelta
    d0, d1 = date.fromisoformat(wylot), date.fromisoformat(powrot)
    kol = []
    cur = d0
    while cur <= d1:
        iso = cur.isoformat()
        if iso in mapa_zd and mapa_zd[iso]:
            kol.append(f"{iso[5:]}: {mapa_zd[iso]}")
        cur += timedelta(days=1)
    if kol:
        return f"<div style='margin-top:6px;padding:5px 8px;border-radius:6px;background:rgba(218,54,51,0.16);border:1px solid #da3633;color:#ff7b72'>⚠️ <b>Kolizja (Shifter / Kalendarz):</b> {' | '.join(kol)}</div>"
    return "<div style='margin-top:6px;color:#74c69d'>✅ <b>Shifter + Kalendarz Google:</b> Termin całkowicie wolny</div>"


def zbuduj_ics_podrozy(tytul, w, pw, gt, gp, opis):
    """Tworzy plik kalendarza .ics dla wybranej oferty podrozy."""
    import re
    h1 = (re.findall(r"(\d{2}:\d{2})", str(gt)) or ["08:00"])[0].replace(":", "") + "00"
    h2 = (re.findall(r"(\d{2}:\d{2})", str(gp)) or ["20:00"])[-1].replace(":", "") + "00"
    d1, d2 = w.replace("-", ""), pw.replace("-", "")
    czysty_opis = re.sub(r"<[^>]+>", " ", str(opis)).replace("\n", " ").strip()
    return "\r\n".join([
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//SkanerPodrozyPro//PL",
        "BEGIN:VEVENT", f"UID:{d1}-{d2}-{abs(hash(tytul))}@skanerpro",
        f"DTSTART:{d1}T{h1}", f"DTEND:{d2}T{h2}",
        f"SUMMARY:{tytul}", f"DESCRIPTION:{czysty_opis}",
        "END:VEVENT", "END:VCALENDAR"
    ])

def odznaka(linia):
    """Dokumentacja funkcji odznaka."""
    l = linia.lower()
    st = {"ryanair":("FR","#073590","#f1c933"),"wizz":("W6","#c6007e","#fff"),"lot":("LO","#003580","#fff"),"lufthansa":("LH","#05164d","#ffad00"),"easyjet":("U2","#ff6600","#fff"),"klm":("KL","#00a1de","#fff"),"swiss":("LX","#d52b1e","#fff"),"sas":("SK","#000066","#fff"),"norwegian":("DY","#d81939","#fff"),"pociąg":("PKP/FLX","#1f6feb","#fff")}
    for k,(c,bg,fg) in st.items():
        if k in l: return f"<span style='background:{bg};color:{fg};padding:2px 6px;border-radius:5px;font-weight:bold;font-size:0.72rem;margin-right:5px'>{c}</span>{linia}"
    return f"✈️ {linia}"


def zbuduj_dodatki_karty(uid, o, pog_txt, noce_cnt, pelny_budzet, srednia_c):
    """Dokumentacja funkcji zbuduj_dodatki_karty."""
    import re
    from datetime import date
    dni = max(1, (date.fromisoformat(o['powrot']) - date.fromisoformat(o['wylot'])).days + 1)
    m_h = re.findall(r"~([0-9]+)h", str(o.get('netto','')))
    pob_h = int(m_h[0]) if m_h else (dni * 10)
    k = str(o.get('kod') or o.get('cel') or '').upper()
    stawka_dzien = 340 if any(x in k for x in ('STN','LTN','LGW','LHR','MAN','DUB','OSL','TRF','NYO','CPH','BVA','ORY','CDG','AMS','EIN')) else (180 if any(x in k for x in ('PRG','BUD','PRAGA','BUDAP')) else 240)
    kiesz = dni * stawka_dzien
    budzet_caly = pelny_budzet + kiesz
    czy_lot = (o.get('kod') != 'BUS')
    rzeczy = ["Dokumenty + karta płatnicza + powerbank"]
    if czy_lot:
        rzeczy.append("Mały plecak 40x20x25 cm (limit Ryanair/Wizz)")
    else:
        rzeczy.append("Dowolny plecak / torba (brak limitów bagażu lotniczego i płynów 100 ml)")
    if "❄️" in pog_txt or "🧥" in pog_txt: rzeczy.append("Ciepła kurtka, czapka i wygodne nieprzemakalne buty")
    elif "🌧️" in pog_txt or "deszcz" in pog_txt: rzeczy.append("Kurtka przeciwdeszczowa / składany parasol")
    elif "☀️" in pog_txt: rzeczy.append("Okulary przeciwsłoneczne, krem UV i przewiewne ubrania")
    else: rzeczy.append("Bluza na wieczór i wygodne buty do chodzenia")
    if noce_cnt > 0:
        rzeczy.append(f"Zestaw na {noce_cnt} noc(e)" + (" + mini kosmetyczka (płyny do 100 ml)" if czy_lot else " + kosmetyczka"))
    if any(x in k for x in ("STN","LTN","LGW","LHR","MAN","DUB","LONDYN","MANCHESTER","DUBLIN")): rzeczy.append("🔌 Przejściówka UK/IE (Typ G)")
    dw_start = o['opcje_tr'][0][0].split('->')[-1].rstrip(')') if (o.get('kod')=='BUS' and o.get('opcje_tr') and '->' in o['opcje_tr'][0][0]) else ''
    plan_h = generuj_plan_zwiedzania_html(uid, o.get('kod',''), o.get('cel',''), pob_h, dw_start)
    kiesz_h = f"<div style='margin-top:6px'><b>💶 Kieszonkowe na miejscu ({dni} dni × ~{stawka_dzien} zł):</b> ~{kiesz} zł &nbsp;|&nbsp; <b style='color:#ffd166'>Całkowity koszt wyjazdu (wszystko wliczone): ~{budzet_caly} zł</b></div>"
    pack_h = f"<div style='margin-top:6px'><b>🎒 Checklista pakowania:</b> {' • '.join(rzeczy)}</div>"
    return kiesz_h + pack_h + generuj_info_ratunkowe_kraju(o.get('kod') if o.get('kod')!='BUS' else o.get('cel')) + plan_h

def wykonaj_skan(p):
    """Dokumentacja funkcji wykonaj_skan."""
    import traceback
    for _proba in range(2):
        try:
            STAN["szuka"], STAN["stop"], STAN["procent"] = True, False, 2
            wyb_m = p.get("miesiace") or ["3M"]
            wd, wc, wr, wyd = generuj_okna(wyb_m)
            tryb = p.get("tryb", "3")
            lotniska = sorted(p.get("lotniska", ["WRO"]), key=lambda x: DYSTANS_OD_WRO.get(x, 999))
            stops, min_c = int(p.get("stops", 1)), int(p.get("min_c", 0))
            max_w, max_cb, max_r = int(p.get("max_w", 450)), int(p.get("max_cb", 250)), int(p.get("max_r", 150))
            cf_low = (p.get("cel") or "ALL").strip().lower()

            zad = []
            if tryb in ["1","3"]: zad += [(w,pw,gw,gp,et,max_w,"DLUGIE") for w,pw,gw,gp,et in wd]
            if tryb in ["3","4"]: zad += [(w,pw,gw,gp,et,int(max_w*2.2),"WAK") for w,pw,gw,gp,et in generuj_okna_wakacyjne(wyb_m)]
            if tryb in ["2","3"]: zad += [(w,pw,gw,gp,et,max_cb,"CB") for w,pw,gw,gp,et in wc]
            if max_r > 0 and tryb in ["1","3"]: zad += [(w,pw,gw,gp,et,max_r,"ROBOCZE") for w,pw,gw,gp,et in wr]

            total = max(1, len(lotniska) * len(zad))
            wolne_tok = oblicz_budzet_tokenow(bool(p.get("odblokuj")))["wolne"]
            uwaga_brak_tok = " ⚠️ Brak wolnych tokenów API — wyłączono nowe loty (zeskanowano pociągi, autobusy i cache)." if (p.get("samoloty", True) and wolne_tok <= 0) else "" 
            srednie_cel = {}
            cache = wczytaj_bezpieczny_cache(CACHE_FILE)
            ts, wyniki, licznik, zuzyto_live, t_start, mapa_kal = time.time(), [], 0, 0, time.time(), wczytaj_zdarzenia()

            for st in (lotniska if p.get("samoloty", True) else []):
                doj_h, doj_k, doj_op, doj_lk = DOJAZD_Z_WRO.get(st, (3.0, 120, "Dojazd PKP / FlixBus z Wrocławia", "https://koleo.pl"))
                for w, pw, gw, gp, et, lmax, typ in zad:
                    if STAN["stop"]: break
                    licznik += 1
                    STAN["procent"] = min(98, int((licznik / total) * 100))
                    eta_s = int(((time.time() - t_start) / max(1, licznik)) * (total - licznik))
                    STAN["postep"] = f"Okno {licznik}/{total} ({STAN['procent']}%) | Zebrano: {len(wyniki)} ofert | ~{eta_s}s | {st}: {w}"
                    kc = f"{st}_{w}_{pw}_{gw}_{gp}_{stops}_v5"
                    if kc in cache and (wolne_tok <= 0 or (ts - cache[kc]["ts"]) < 604800):
                        zap = cache[kc]["oferty"]
                        wiek_dni = int((ts - float(cache[kc].get("ts", ts))) // 86400)
                    elif wolne_tok > zuzyto_live:
                        params = {"engine":"google_travel_explore","departure_id":st,"arrival_area_id":"/m/02j9z","outbound_date":w,"return_date":pw,"stops":stops,"currency":"PLN","hl":"pl","api_key":pobierz_aktywny_klucz()}
                        if gw: params["outbound_times"] = gw
                        if gp: params["return_times"] = gp
                        try:
                            zuzyto_live += 1
                            time.sleep(0.10)
                            resp = requests.get(API_URL, params=params, timeout=25).json()
                            kand = sorted([it for it in (resp.get("destinations") or []) if it.get("flight_price") is not None], key=lambda x: x.get("flight_price"))
                            zap = []
                            for item in kand[:(25 if cf_low!="all" else 12)]:
                                prz = item.get("number_of_stops", 0)
                                if (stops==1 and prz>0) or (stops==2 and prz>1): continue
                                kod, miasto, kraj = item.get("destination_airport",{}).get("code",""), item.get("name","?"), item.get("country","")
                                cena, linia, gt, gp_txt, t_arr, p_dep, p_arr = item.get("flight_price"), item.get("airline","?"), "", "", "", "", ""
                                if False and kod and cena <= lmax:
                                    det = dociagnij_jeden_lot(st, kod, w, pw, gw, gp, stops)
                                zap.append({"kod":kod,"miasto":miasto,"kraj":kraj,"cena":cena,"linia":linia,"gt":gt,"gp":gp_txt,"t_arr":t_arr,"p_dep":p_dep,"p_arr":p_arr,"gw":gw,"gp_f":gp})
                            cache[kc] = {"ts":ts,"oferty":zap}
                            wiek_dni = 0
                            zapisz_bezpieczny_cache(CACHE_FILE, cache)
                        except Exception: zap = []
                    else:
                        zap = []
                        if not uwaga_brak_tok: uwaga_brak_tok = ' ⚠️ Wyczerpano wolną pulę tokenów w trakcie skanu — dokończono pociągami, autobusami i cache.'

                    for it in zap:
                        if cf_low != "all" and cf_low not in f"{it['kod']} {it['miasto']} {it.get('kraj','')}".lower(): continue
                        if min_c <= it["cena"] <= lmax:
                            km, t_min, t_koszt, opcje_tr = TRANSFERY_MIASTA.get(it["kod"], (18, 30, 65, [("Autobus lotniskowy / Kolej miejska", "30 min", "ok. 65 zł (2 str.)", "https://google.com")]))
                            fl = next((v for k,v in FLAGI.items() if k in f"{it.get('kraj','')} {it['miasto']}".lower()), "🌍")
                            przed_r = "do 18:00" in et
                            c_netto, c_kol, ostrz_pow = oblicz_czas_netto_i_powrot(w, pw, et, it.get("t_arr",""), it.get("p_dep",""), it.get("p_arr",""), t_min, doj_h, przed_r)
                            kal = [f"{(date.fromisoformat(w)+timedelta(days=i)).isoformat()[5:]}: {wyd[(date.fromisoformat(w)+timedelta(days=i)).isoformat()]}" for i in range((date.fromisoformat(pw)-date.fromisoformat(w)).days+1) if (date.fromisoformat(w)+timedelta(days=i)).isoformat() in wyd]
                            if ostrz_pow: kal.append(ostrz_pow)
                            po_noc = "D1" in et
                            ostrz_audyt, lk_utr, lk_str = audyt_podrozy(st, f"{it['kod']} {it['miasto']}".strip(), it.get("kraj",""), w, pw, doj_h, "", po_noc, None, it.get("t_arr",""), it.get("p_dep",""))
                            kal.extend(ostrz_audyt)
                            razem = it["cena"] + t_koszt + (doj_k if st != "WRO" else 0)
                            srednie_cel.setdefault(it["kod"], []).append(razem)
                            wyniki.append({"typ":typ,"start":st,"flaga":fl,"cel":f"{it['kod']} {it['miasto']}".strip(),"kod":it["kod"],"km":km,"t_min":t_min,"t_koszt":t_koszt,"opcje_tr":opcje_tr,"doj_h":doj_h,"doj_k":doj_k,"doj_op":doj_op,"doj_lk":doj_lk,"netto":c_netto,"n_kol":c_kol,"wylot":w,"powrot":pw,"et":et,"gt":it["gt"],"gp":it["gp"],"gw":it.get("gw",""),"gp_f":it.get("gp_f",""),"cena":it["cena"],"razem":razem,"linia":it["linia"],"src_badge":(f"<span style='background:#1b4332;color:#74c69d;padding:2px 6px;border-radius:6px;font-size:0.7rem;margin-left:4px'>🟢 LIVE</span>" if wiek_dni==0 else f"<span style='background:#4a3b00;color:#ffd166;padding:2px 6px;border-radius:6px;font-size:0.7rem;margin-left:4px'>🟡 Cena orientacyjna (Cache {wiek_dni}d — kliknij Odśwież kurs)</span>"),"kal":" | ".join(kal),"link":link_przewoznika(it["linia"],st,it["kod"] or it["miasto"],w,pw),"lk_utr":lk_utr,"lk_str":lk_str})

            chce_poc, chce_bus = bool(p.get("pociagi", p.get("ladowe", True))), bool(p.get("autobusy", p.get("ladowe", True)))
            if (chce_poc or chce_bus) and tryb in ["1","2","3"]:
                okna_l = ([(x[0],x[1],"DLUGIE",max_w,"~3 dni") for x in wd] if tryb in ["1","3"] else []) + ([(x[0],x[1],"CB",max_cb,"City Break") for x in wc] if tryb in ["2","3"] else []) + ([(x[0],x[0],"ROBOCZE",max_r,"Dni Robocze (1 dzień)") for x in wr] if tryb in ["1","3"] else [])
                for w, pw, typ_s, lim_s, et_s in okna_l:
                    for item_l in TRASY_LADOWE_WRO:
                        if ("pociąg" in item_l[0].lower() and not chce_poc) or ("autobus" in item_l[0].lower() and not chce_bus): continue
                        cel_l, fl_l, czas_l, koszt_l, opis_l, link_l, orig_m, dest_m = item_l[:8]
                        godz_tam = item_l[8] if len(item_l) > 8 else 'wg rozkładu'
                        godz_pow = item_l[9] if len(item_l) > 9 else 'wg rozkładu'
                        peron_info = item_l[10] if len(item_l) > 10 else ''
                        if cf_low != "all" and cf_low not in cel_l.lower(): continue
                        kl_m = next((k for k in ("PRAG","DREZN","BERLIN","WIED","BUDAP") if k in cel_l.upper()), cel_l.split("—")[0].split("(")[0].strip().upper())
                        czy_bus_trasa = ("autobus" in cel_l.lower())
                        live_info = pobierz_flixbus_live(kl_m, w, pw) if czy_bus_trasa else pobierz_pociag_live(kl_m, w, pw)
                        po_noc_l = ((date.fromisoformat(w) - date(2027, 1, 2)).days % 8 == 4)
                        if not live_info:
                            okno_w = "od 16:00 (po nocce)" if po_noc_l else "kursy poranne/dzienne"
                            godz_tam = f"czas przejazdu ~{czas_l}h ({okno_w} — kliknij Rozkład/Bilety ↗)"
                            godz_pow = f"czas przejazdu ~{czas_l}h (powrót przed pracą — sprawdź w linku ↗)"
                        if live_info:
                            godz_tam = live_info["gt"]
                            godz_pow = live_info["gp"]
                            if live_info.get("cena"):
                                koszt_l = live_info["cena"]
                            dt_a = datetime.strptime(live_info["t_arr"], "%Y-%m-%d %H:%M")
                            dt_d = datetime.strptime(live_info["p_dep"], "%Y-%m-%d %H:%M")
                            pobyt_min = int((dt_d - dt_a).total_seconds() // 60)
                            t_arr_aud, p_dep_aud = live_info["t_arr"], live_info["p_dep"]
                            badge_l = "<span style='background:#1b4332;color:#74c69d;padding:2px 6px;border-radius:6px;font-size:0.7rem;margin-left:4px'>🟢 LIVE (" + ("FlixBus" if czy_bus_trasa else "PKP/DB") + ")</span>"
                        else:
                            pobyt_min = oblicz_pobyt_ladowy_min(w, pw, godz_tam, godz_pow)
                            h_pr_tmp = (godz_tam.split("➔")[1].strip()[:5] if "➔" in str(godz_tam) else "12:00")
                            h_od_tmp = (godz_pow.split("➔")[0].strip()[-5:] if "➔" in str(godz_pow) else "17:30")
                            t_arr_aud, p_dep_aud = f"{w} {h_pr_tmp}", f"{pw} {h_od_tmp}"
                            godz_tam = f"{godz_tam}"
                            badge_l = "<span style='background:#1f6feb33;color:#58a6ff;padding:2px 6px;border-radius:6px;font-size:0.7rem;margin-left:4px'>🚆/🚌 Sprawdź kursy na żywo ↗</span>"
                        if typ_s == "CB" and pobyt_min < 330: continue
                        if min_c <= koszt_l <= lim_s:
                            ostrz_a, lk_utr, lk_str = audyt_podrozy(dest_m, dest_m, cel_l, w, pw, 0, "", False, None, t_arr_aud, p_dep_aud)
                            przew_nazwa = opis_l.split("(")[0].strip()
                            pobyt_txt = f"~{pobyt_min//60}h {pobyt_min%60:02d}m na miejscu ({t_arr_aud[5:]} ➔ {p_dep_aud[5:]})" if pobyt_min > 0 else f"{et_s} (podróż {czas_l}h)"
                            wyniki.append({"typ":typ_s,"start":"WRO","flaga":fl_l,"cel":cel_l,"kod":"BUS","km":0,"t_min":0,"t_koszt":0,"peron":peron_info,"opcje_tr":[(opis_l, f"{czas_l}h w 1 str.", f"{koszt_l} zł (2 str.)", link_l)],"doj_h":0,"doj_k":0,"doj_op":"Wyjazd bezp. z Wrocławia","doj_lk":link_l,"netto":pobyt_txt,"n_kol":"#74c69d","wylot":w,"powrot":pw,"et":przew_nazwa,"gt":godz_tam,"gp":godz_pow,"gw":"","gp_f":"","cena":koszt_l,"razem":koszt_l,"linia":przew_nazwa,"src_badge":badge_l,"kal":" | ".join(ostrz_a),"link": generuj_link_ladowy(cel_l, w, pw, po_noc_l),"lk_utr":lk_utr,"lk_str":lk_str})

            def sekcja(tytul, of, kod_sek="DLUGIE"):
                if not of: return f"<div class='sekcja-box' data-sek='{kod_sek}'><h2>{tytul}</h2><p style='color:#8b949e'>Brak ofert.</p></div>"
                of.sort(key=lambda x: (x["wylot"], x["razem"]))
                of = of[:120]
                c = [o["razem"] for o in of]; cmin, cmax = min(c), max(c); kr = (cmax-cmin)/3 if cmax>cmin else 1; p1, p2 = cmin+kr, cmin+2*kr
                gr = [(f"1. Najbardziej korzystne (do {int(p1)} zł)","#1b4332","#74c69d",[o for o in of if o["razem"]<=p1]),(f"2. Średnio korzystne ({int(p1)+1}–{int(p2)} zł)","#4a3b00","#ffd166",[o for o in of if p1<o["razem"]<=p2]),(f"3. Najdroższe (powyżej {int(p2)} zł)","#4a151b","#ff758f",[o for o in of if o["razem"]>p2])]
                h = f"<div class='sekcja-box' data-sek='{kod_sek}'><h2>{tytul} ({len(of)})</h2>"
                for ng, bg, col, lst in gr:
                    h += f"<div class='card' style='border-left:5px solid {col};background:{bg}22'><h3 style='color:{col}'>{ng}</h3>"
                    if not lst: h += "<p>Brak ofert</p></div>"; continue
                    for idx, o in enumerate(lst):
                        uid = f"{o['typ']}_{o['start']}_{o['kod']}_{o['wylot']}_{idx}_{id(o)}"
                        kb = f"<div class='warn'>⚠️ {o['kal']}</div>" if o['kal'] else ""
                        brak_g = not o['gt'] or o['gt'] == "link"
                        gt_txt = o['gt'] if not brak_g else "brak dokładnej godz."
                        gp_txt = o['gp'] if o['gp'] and o['gp'] != "link" else "brak dokładnej godz."
                        btn_g = f"<button type='button' class='sec' style='padding:4px 8px;font-size:0.75rem' onclick=\"dociagnijGodz('{uid}','{o['start']}','{o['kod']}','{o['wylot']}','{o['powrot']}','{o['gw']}','{o['gp_f']}',{stops})\">⚡ Dociągnij godziny (1 token)</button>" if (brak_g and len(o['kod'])==3 and o['kod']!="BUS") else (f"<button type='button' class='sec' style='padding:4px 8px;font-size:0.75rem;background:#d97706' onclick=\"dociagnijGodz('{uid}','{o['start']}','{o['kod']}','{o['wylot']}','{o['powrot']}','{o['gw']}','{o['gp_f']}',{stops})\">🔄 Odśwież kurs (1 token)</button>" if len(o['kod'])==3 and o['kod']!="BUS" else "")
                        tr_h = "".join([f"<li><b>{n}</b> — czas: {cz}, koszt: <b>{ks}</b> • <a href='{o['link'] if o.get('kod')=='BUS' else lk}' target='_blank' rel='noopener noreferrer' style='color:#58a6ff'>Rozkład / Bilety ({o['wylot']}) ↗</a></li>" for n,cz,ks,lk in o['opcje_tr']])
                        doj_h = f"<li>Dojazd z/do WRO (<b>{o['start']}</b>): {o['doj_op']} (~{o['doj_h']}h w 1 str., ok. {o['doj_k']} zł w 2 str.) • <a href='{generuj_link_ladowy(o['start'] + ' ' + o['doj_op'], o['wylot'], o['powrot'])}' target='_blank' rel='noopener noreferrer' style='color:#58a6ff'>Rozkład PKP/FlixBus ↗</a></li>" if o['start'] != "WRO" else ""
                        et_pow = '🚶 Powrót: Stare Miasto ➔ Dworzec ↗' if o.get('kod')=='BUS' else '🚌 Powrót: Centrum ➔ Lotnisko ↗'
                        str_link = f" &nbsp;|&nbsp; <a href='{o['lk_str']}' target='_blank' rel='noopener noreferrer' style='color:#74c69d'>{et_pow}</a>" if o.get("lk_str") else ""
                        peron_html = f"<div style='margin-top:4px'>🚏 <b>Miejsce odjazdu / Peron:</b> {o['peron']}</div>" if o.get('peron') else ""
                        noce_cnt, noce_koszt, noce_lk = szacuj_nocleg(o['kod'] if o['kod']!='BUS' else o['cel'], o['cel'], o['wylot'], o['powrot'], 'DLUGIE' if (o['typ']=='CB' and o['wylot']!=o['powrot']) else o['typ'])
                        sr_c = (sum(srednie_cel.get(o['kod'],[]))/len(srednie_cel[o['kod']])) if len(srednie_cel.get(o['kod'],[]))>=2 else 0; znizka = int(round((1 - o['razem']/sr_c)*100)) if sr_c>0 else 0; badge_ok = f"<span style='background:#1b4332;color:#74c69d;padding:2px 6px;border-radius:6px;font-size:0.7rem;margin-left:4px'>🔥 -{znizka}% vs śr.</span>" if znizka>=15 else ''; pelny_budzet = o['razem'] + noce_koszt
                        ics_q = urllib.parse.urlencode({"t": f"Wyjazd: {o['cel']} ({o['start']})", "w": o['wylot'], "p": o['powrot'], "gt": o['gw'], "gp": o['gp'], "o": f"{o['linia']} | Bilety+Transfer: {o['razem']} zł"})
                        ics_btn = f" • <a href='/api/ics?{ics_q}' download='podroz.ics' style='color:#74c69d;font-weight:bold'>📅 Zapisz w Kalendarzu (.ics) ↗</a>"
                        nocl_html = (f"<div style='margin-top:6px;padding:6px;background:rgba(88,166,255,0.1);border-radius:6px'><b>🛏️ Opcjonalny nocleg w centrum ({noce_cnt} noc — unikasz 30h bez snu):</b> +~{noce_koszt} zł (razem: <b>~{pelny_budzet} zł</b>) • <a href='{noce_lk}' target='_blank' rel='noopener noreferrer' style='color:#58a6ff'>Sprawdź hotel w centrum ↗</a></div>" if (o['typ']=='CB' and noce_cnt>0) else f"<div style='margin-top:6px'><b>🏨 Noclegi ({noce_cnt} noce):</b> ~{noce_koszt} zł &nbsp;|&nbsp; <b style='color:#74c69d'>Pełny budżet z noclegiem: ~{pelny_budzet} zł</b> • <a href='{noce_lk}' target='_blank' rel='noopener noreferrer' style='color:#58a6ff'>Sprawdź noclegi (Booking) ↗</a></div>") if noce_cnt > 0 else "<div style='margin-top:6px'><b>🏨 Noclegi:</b> 0 zł (powrót tego samego dnia)</div>"
                        h += f"<div class='row-box boarding-pass' data-kind='{'land' if o.get('kod')=='BUS' else 'flight'}' data-flaga='{o['flaga']}'><div class='row-main'><div>{generuj_herb_svg(o['start'])}<b>{o['start']}</b> ➔ {o['flaga']} <b>{o['cel']}</b>{kb}<div style='color:#8b949e;font-size:0.76rem;margin-top:3px'>{o['wylot']} / {o['powrot']} • {o['et']}</div></div><div style='text-align:right'><b style='color:{col};font-size:1.05rem'>{o['razem']} zł</b>{badge_ok}<div style='color:{o['n_kol']};font-size:0.78rem'>{o['netto']}</div></div></div><div style='margin-top:8px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px'><div>{logo_przewoznika(o['linia'], o['cel'])} <span style='background:#161b22;border:1px solid #30363d;padding:2px 7px;border-radius:10px;font-size:0.74rem;margin-left:4px'>{szacuj_pogode(o['kod'] if o['kod']!='BUS' else o['cel'], o['wylot'], o['powrot'])}</span>{o.get('src_badge','')}</div><div><button type='button' class='pill fav-btn' data-fav='{o['start']}_{o['cel']}_{o['wylot']}' style='padding:4px 8px;margin-right:4px' onclick='toggleFav(this,this.dataset.fav)'>☆</button><button type='button' class='sec' style='padding:5px 10px;font-size:0.75rem' onclick=\"toggleDet('{uid}')\">Rozwiń ▼</button> <a class='btn' href='{o['link']}' target='_blank' rel='noopener noreferrer'>Kup / Przewoźnik ↗</a><button type='button' class='pill' style='background:#238636;color:#fff;border:none;margin-left:4px' onclick=\"pobierzICS('Wyjazd: {o['cel']}', '{o['wylot']}', '{o['powrot']}', '{o['linia']} | Koszt: {o['razem']} zl')\">📅 .ics</button></div></div><div id='det_{uid}' class='det-box' style='display:none'><div id='godz_{uid}'><b>{logo_przewoznika(o['linia'], o['cel'])} TAM:</b> {gt_txt} &nbsp;|&nbsp; <b>POWRÓT:</b> {gp_txt} {btn_g}</div>{sprawdz_kolizje_terminu(o['wylot'], o['powrot'], mapa_kal)}{peron_html}{nocl_html}{zbuduj_dodatki_karty(uid, o, szacuj_pogode(o['kod'] if o['kod']!='BUS' else o['cel'], o['wylot'], o['powrot']), noce_cnt, pelny_budzet, 0)}<div style='margin-top:6px'><b>💰 Koszt transportu:</b> Bilet {o['cena']} zł + Transfer {o['t_koszt']} zł {f'+ Dojazd WRO {o["doj_k"]} zł' if o['start']!='WRO' else ''} = <b>{o['razem']} zł</b></div><div style='margin-top:6px'><b>{'🚌 Połączenie z Wrocławia:' if o.get('kod')=='BUS' else f"🚌 Dojazd ({o['km']} km, ~{o['t_min']} min):"}</b><ul style='margin:4px 0 0 18px;padding:0'>{doj_h}{tr_h}</ul></div><div style='margin-top:6px'><b>🚦 Audyt utrudnień:</b> <a href='{o['lk_utr']}' target='_blank' rel='noopener noreferrer' style='color:#58a6ff'>{'🚶 Spacer: Dworzec ➔ Stare Miasto ↗' if o.get('kod')=='BUS' else '🚌 Przylot: Lotnisko ➔ Centrum ↗'}</a>{str_link}{ics_btn}</div></div></div>"
                    h += "</div>"
                return h + "</div>"

            STAN["html"] = sekcja("I. WYJAZD 3-4 DNIOWY / POCIĄG / AUTOBUS",[o for o in wyniki if o["typ"]=="DLUGIE"],"DLUGIE") + sekcja("II. CITY BREAK BEZ NOCLEGU",[o for o in wyniki if o["typ"]=="CB"],"CB") + sekcja("III. DNI ROBOCZE (OKAZJE)",[o for o in wyniki if o["typ"]=="ROBOCZE"],"ROBOCZE") + sekcja("IV. URLOP / WAKACJE (6–14 DNI)",[o for o in wyniki if o["typ"]=="WAK"],"WAK")
            STAN["procent"] = 100
            zapisz_historie_skanu(p, STAN["html"], len(wyniki))
            STAN["postep"] = f"Zakończono! Znaleziono {len(wyniki)} połączeń (API: ~{zuzyto_live}).{uwaga_brak_tok}"
            STAN["wersja_wynikow"] += 1
            STAN["szuka"] = False
            break
        except Exception as _skan_err:
            _tb = traceback.format_exc()
            STAN["msg"] = "🤖 Wykryto błąd podczas skanu — AI naprawia kod w locie..."
            _ok, _info = napraw_wyjatek_w_locie("web_app.py", _tb)
            if _ok and _proba == 0:
                STAN["msg"] = "✅ Naprawiono kod! Wznawiam skanowanie..."
                continue
            STAN["msg"] = f"❌ Błąd skanowania: {_skan_err}"
            STAN["szuka"] = False
            break

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.startswith("/api/ics?"):
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            ics = zbuduj_ics_podrozy(qs.get("t",["Podróż"])[0], qs.get("w",["2026-06-01"])[0], qs.get("p",["2026-06-04"])[0], qs.get("gt",["08:00"])[0], qs.get("gp",["20:00"])[0], qs.get("o",[""])[0])
            self.send_response(200); self.send_header("Content-Type","text/calendar; charset=utf-8"); self.send_header("Content-Disposition","attachment; filename=podroz.ics"); self.end_headers(); self.wfile.write(ics.encode("utf-8")); return
        if self.path == "/api/audyt":
            txt_a = uruchom_audyt_prawdziwosci(sprawdz_live_api=False)
            self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(json.dumps({"html": txt_a.replace("\n","<br>")}).encode("utf-8")); return
        if self.path == "/api/historia":
            self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(json.dumps(pobierz_liste_historii()).encode()); return
        if self.path.startswith("/api/budzet"):
            unl = "unlock=1" in self.path
            b = oblicz_budzet_tokenow(unl)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(b).encode("utf-8"))
            return

        if self.path == "/status":
            self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers()
            self.wfile.write(json.dumps({"szuka":STAN["szuka"],"procent":STAN["procent"],"postep":STAN["postep"],"wersja":STAN["wersja_wynikow"],"html":STAN["html"]}).encode())
        elif self.path == "/tokeny":
            self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers()
            self.wfile.write(json.dumps(pobierz_saldo_tokenow()).encode())
        else:
            self.send_response(200); self.send_header("Content-Type","text/html; charset=utf-8"); self.end_headers()
            self.wfile.write(STRONA_GLOWNA.encode())
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))) or b"{}")
        if self.path == "/szukaj" and not STAN["szuka"]:
            threading.Thread(target=wykonaj_skan, args=(body,), daemon=True).start()
            self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
        elif self.path == "/stop":
            STAN["stop"] = True; STAN["szuka"] = False; STAN["postep"] = "⏹ Przerwano skanowanie."; self.send_response(200); self.end_headers(); self.wfile.write(b"OK")
        elif self.path == "/api/historia/wczytaj":
            hid = str(body.get("id",""))
            it = next((x for x in (json.load(open(HISTORIA_FILE, encoding="utf-8")) if os.path.exists(HISTORIA_FILE) else []) if str(x.get("id"))==hid), None)
            if it: STAN["html"] = it["html"]; STAN["wersja_wynikow"] += 1; STAN["postep"] = "📚 Wczytano: " + it["etykieta"]
            self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(json.dumps({"ok":bool(it)}).encode())
        elif self.path == "/api/koszt":
            wyn = oszacuj_koszt_skanu(body.get("lotniska"), body.get("miesiace"), body.get("tryb","3"), body.get("stops",1), body.get("max_r",150), body.get("cel","ALL"), bool(body.get("odblokuj")), bool(body.get("samoloty", True)))
            self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers(); self.wfile.write(json.dumps(wyn).encode("utf-8"))
        elif self.path == "/tlumacz":
            txt_in = body.get("txt", "").strip()
            sl, tl = body.get("sl", "pl"), body.get("tl", "en")
            map_mm = {"pl": "pl-PL", "en": "en-GB", "it": "it-IT", "es": "es-ES", "de": "de-DE"}
            try:
                wyn = MyMemoryTranslator(source=map_mm.get(sl, sl), target=map_mm.get(tl, tl), email="contact@omnia-node.local").translate(txt_in)
            except Exception:
                try:
                    wyn = GoogleTranslator(source=sl, target=tl).translate(txt_in)
                except Exception as e:
                    wyn = f"[Błąd: {e}]"
            self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers()
            self.wfile.write(json.dumps({"wynik": wyn}).encode())
        elif self.path == "/godz":
            det = dociagnij_rozklad_ladowy_serpapi(body["kod"],body["w"],body["p"]) if len(str(body.get("kod","")))>3 else dociagnij_jeden_lot(body["st"],body["kod"],body["w"],body["p"],body["gw"],body["gp"],body["stops"])
            self.send_response(200); self.send_header("Content-Type","application/json"); self.end_headers()
            self.wfile.write(json.dumps({"ok":bool(det), **(det or {})}).encode())

if __name__ == "__main__":
    print("OTWÓRZ W CHROME: http://127.0.0.1:8765")
    os.system("am start -a android.intent.action.VIEW -d http://127.0.0.1:8765 com.android.chrome >/dev/null 2>&1 || true")
    srv=ThreadingHTTPServer(("127.0.0.1",8765),Handler)
    try: srv.serve_forever()
    except KeyboardInterrupt: srv.server_close(); print("\nZatrzymano serwer WWW.")
