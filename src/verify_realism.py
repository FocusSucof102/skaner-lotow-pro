import os, sys, json, time, random
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import CACHE_FILE
from calendar_sync import generuj_okna, wczytaj_zdarzenia
from geo_data import TRASY_LADOWE_WRO, TRANSFERY_MIASTA
from api_client import wczytaj_bezpieczny_cache, dociagnij_jeden_lot

def uruchom_audyt_prawdziwosci(sprawdz_live_api=False):
    """Dokumentacja funkcji uruchom_audyt_prawdziwosci."""
    raport = ["🛡️ <b>AUDYT PRAWDZIWOŚCI DANYCH (Daty, Godziny, Koszty)</b>\n"]
    kotwica = date(2027, 1, 2)
    nadpisania, _ = wczytaj_zdarzenia()
    wd, wc, wr, _ = generuj_okna(["6M"])

    # 1. Kontrola 100% okien z grafikiem 4/4 i nockami
    kolizje_pracy, ostrz_nocka = 0, 0
    for w, pw, gw, gp, et in wd + wc:
        d1, d2 = date.fromisoformat(w), date.fromisoformat(pw)
        cur = d1
        while cur <= d2:
            ds = cur.isoformat()
            stan = nadpisania.get(ds, "WOLNE" if ((cur - kotwica).days % 8) >= 4 else "PRACA")
            if stan != "WOLNE":
                kolizje_pracy += 1
            cur += timedelta(days=1)
        po_nocce = ((d1 - kotwica).days % 8 == 4) and (w not in nadpisania)
        if po_nocce and gw and int(gw.split(",")[0]) < 15:
            ostrz_nocka += 1

    raport.append(f"1️⃣ <b>Grafik 4/4 i Kalendarz:</b> sprawdzono {len(wd)+len(wc)} okien — błędy dni roboczych: <b>{kolizje_pracy}</b>, zbyt wczesne wyloty po nocce: <b>{ostrz_nocka}</b>.")

    # 2. Kontrola wieku cache i spójności czasowej
    cache = wczytaj_bezpieczny_cache(CACHE_FILE)
    now = time.time()
    swieze, stare, probki = 0, 0, []
    for k, v in cache.items():
        if not isinstance(v, dict): continue
        wiek_h = (now - float(v.get("ts", 0))) / 3600.0
        if wiek_h <= 24: swieze += 1
        elif wiek_h <= 168: stare += 1
        parts = k.split("_")
        if len(parts) >= 3 and v.get("oferty"):
            for of in v["oferty"]:
                if of.get("kod") and of.get("cena") and parts[1] >= date.today().isoformat():
                    probki.append((parts[0], parts[1], parts[2], of, wiek_h))

    raport.append(f"2️⃣ <b>Świeżość cen lotów:</b> świeże (&lt;24h): <b>{swieze}</b> okien | cache (1–7 dni): <b>{stare}</b> okien | trasy lądowe: <b>{len(TRASY_LADOWE_WRO)}</b> rozkładów.")

    # 3. Kontrola fizyki czasu dla tras lądowych
    bledy_czasu = 0
    for tr in TRASY_LADOWE_WRO:
        if tr[2] <= 0 or tr[3] <= 0: bledy_czasu += 1
    raport.append(f"3️⃣ <b>Fizyka czasu i transferów:</b> błędy obliczeń czasu: <b>{bledy_czasu}</b> (bufor lotniska +90 min oraz transfery 2-str. aktywne).")

    # 4. Wyrywkowy test kontrolny 3 losowych ofert (opcjonalnie 1 zapytanie LIVE API)
    if probki:
        wylosowane = random.sample(probki, min(3, len(probki)))
        raport.append("\n4️⃣ <b>Wyrywkowa kontrola losowych ofert:</b>")
        for idx, (st, w, pw, of, wh) in enumerate(wylosowane):
            _, _, tk, _ = TRANSFERY_MIASTA.get(of["kod"], (15, 25, 45, []))
            status_src = f"LIVE ({int(wh)}h temu)" if wh <= 24 else f"Cache ({int(wh//24)}d temu)"
            if sprawdz_live_api and idx == 0:
                det = dociagnij_jeden_lot(st, of["kod"], w, pw)
                if det and det.get("cena"):
                    roznica = int(det["cena"]) - int(of["cena"])
                    status_src = f"ZWERYFIKOWANO LIVE TERAZ: {det['cena']} zł (różnica: {roznica:+d} zł)"
            raport.append(f"• <b>{st} ➔ {of['kod']} {of.get('miasto','')}</b> ({w}/{pw}): bilet <b>{of['cena']} zł</b> + transfer {tk} zł [{status_src}]")

    return "\n".join(raport)

if __name__ == "__main__":
    print(uruchom_audyt_prawdziwosci(sprawdz_live_api=False).replace("<b>","").replace("</b>",""))
