"""
Moduł: calendar_sync.py
Opis: Zarządza harmonogramem pracy i dni wolnych użytkownika.
      Łączy stały 8-dniowy cykl Zmiany A (R, R, N, N, 4 dni wolnego),
      ręczne nadpisania z kopii zapasowej aplikacji Shifter (shifter-backup-*.json),
      lokalny kalendarz (moje_dni.json) oraz prywatny kalendarz Google (.ics).
"""
import os
import glob
import json
from datetime import date, timedelta
import requests
from config import ICAL_URL, LOCAL_CALENDAR, SLOWA_BLOKUJACE


def wczytaj_zdarzenia():
    """
    Odczytuje wszystkie źródła kalendarza i zwraca dwa słowniki:
    - nadpisania: {data_ISO: 'WOLNE' | 'PRACA'} (twarde blokady i urlopy)
    - wydarzenia: {data_ISO: opis_wydarzenia} (sprawy do przełożenia -> ostrzeżenie w tabeli)
    """
    nadpisania, wydarzenia = {}, {}

    # 1. Najnowszy backup z aplikacji Shifter w folderze Pobrane (Download)
    pliki = sorted(glob.glob(os.path.expanduser("~/storage/downloads/shifter-backup-*.json")))
    if pliki:
        try:
            prof = json.load(open(pliki[-1], encoding="utf-8"))["profiles"][0]
            for s in prof.get("shifts", []):
                dt = s.get("date")
                st = ((s.get("shiftType") or "") + " " + (s.get("shiftName") or "")).lower()
                if dt:
                    nadpisania[dt] = "WOLNE" if any(k in st for k in ["holiday", "wakacje", "urlop", "off", "wolne", "l4"]) else "PRACA"
            for dt, info in prof.get("dayNotes", {}).items():
                txt = [n.get("text", "") for n in info.get("notes", []) if n.get("text")]
                if txt:
                    opis = ", ".join(txt)
                    if any(w in opis.lower() for w in SLOWA_BLOKUJACE):
                        nadpisania[dt] = "PRACA"
                    else:
                        wydarzenia[dt] = f"Shifter: {opis}"
        except Exception:
            pass

    # 2. Lokalny kalendarz zapisywany z poziomu interfejsu webowego
    if os.path.exists(LOCAL_CALENDAR):
        try:
            for dt, d in json.load(open(LOCAL_CALENDAR, encoding="utf-8")).items():
                op = d.get("opis", "")
                if d.get("typ") == "WOLNE":
                    nadpisania[dt] = "WOLNE"
                elif d.get("typ") == "WAZNE" or any(w in op.lower() for w in SLOWA_BLOKUJACE):
                    nadpisania[dt] = "PRACA"
                elif d.get("typ") == "PRZELOZENIE":
                    wydarzenia[dt] = op or "Sprawa w kalendarzu"
        except Exception:
            pass

    # 3. Prywatny Kalendarz Google / Samsunga przez Tajny Link iCal (.ics)
    if ICAL_URL:
        try:
            ics = requests.get(ICAL_URL, timeout=12).text
            cur_dt, cur_sum = None, ""
            for line in ics.splitlines():
                if line.startswith("DTSTART"):
                    val = line.split(":")[-1][:8]
                    if len(val) == 8 and val.isdigit():
                        cur_dt = f"{val[:4]}-{val[4:6]}-{val[6:8]}"
                elif line.startswith("SUMMARY:"):
                    cur_sum = line[8:].strip()
                elif line.startswith("END:VEVENT") and cur_dt and cur_sum:
                    if any(w in cur_sum.lower() for w in SLOWA_BLOKUJACE):
                        nadpisania[cur_dt] = "PRACA"
                    else:
                        wydarzenia[cur_dt] = f"Kalendarz: {cur_sum}"
                    cur_dt, cur_sum = None, ""
        except Exception:
            pass

    return nadpisania, wydarzenia


def generuj_okna(wybrane_miesiace=None):
    """
    Generuje okna wyjazdowe na 18 miesięcy naprzód od jutra:
    - w_dlugie: wyjazdy 3-4 dniowe (z buforem po nocce D1 i powrotem przed zmianą R)
    - w_cb: szybkie City Breaki bez noclegu (rano->wieczór lub z 1 nocą podróży)
    - w_rob: okna w dniach roboczych (do wyłapywania ekstremalnie tanich okazji)
    """
    nadpisania, wydarzenia = wczytaj_zdarzenia()
    kotwica = date(2027, 1, 2)
    start = date.today() + timedelta(days=1)
    koniec = start + timedelta(days=548)

    mapa = {}
    for i in range((koniec - start).days + 1):
        dzien = start + timedelta(days=i)
        ds = dzien.isoformat()
        mapa[ds] = nadpisania.get(ds, "WOLNE" if ((dzien - kotwica).days % 8) >= 4 else "PRACA")

    w_dlugie, w_cb, w_rob = [], [], []
    d = start
    while d <= koniec - timedelta(days=3):
        d1, d2, d3, d4 = d, d + timedelta(days=1), d + timedelta(days=2), d + timedelta(days=3)
        s1, s2, s3, s4 = d1.isoformat(), d2.isoformat(), d3.isoformat(), d4.isoformat()
        if wybrane_miesiace is not None and len(wybrane_miesiace) == 0:
            return [], [], [], {}
        if wybrane_miesiace and "ALL" not in wybrane_miesiace:
            if "3M" in wybrane_miesiace and (d1 - start).days > 92: break
            if "6M" in wybrane_miesiace and (d1 - start).days > 184: break
            if "3M" not in wybrane_miesiace and "6M" not in wybrane_miesiace and s1[:7] not in wybrane_miesiace:
                d += timedelta(days=1)
                continue
        po_nocce = ((d1 - kotwica).days % 8 == 4) and (s1 not in nadpisania)
        if mapa[s1] == "WOLNE" and mapa[s2] == "WOLNE" and mapa[s3] == "WOLNE":
            gw1 = "16,23" if po_nocce else "05,23"
            if mapa[s4] == "WOLNE":
                w_dlugie.append((s1, s4, gw1, "05,18", "D1 -> D4 (powrót do 18:00)"))
                w_dlugie.append((s2, s4, "05,13", "05,18", "D2 rano -> D4 (powrót do 18:00)"))
            else:
                w_dlugie.append((s1, s3, gw1, "05,18", "D1 -> D3 (powrót do 18:00)"))
            if po_nocce:
                w_cb.append((s1, s2, "17,23", "05,11", "CB: D1 wieczór -> D2 rano"))
            else:
                w_cb.append((s1, s1, "05,10", "18,23", "CB: D1 rano -> wieczór"))
                w_cb.append((s1, s2, "05,10", "05,11", "CB: D1 rano -> D2 rano"))
                w_cb.append((s2, s2, "05,10", "18,23", "CB: D2 rano -> wieczór"))
                w_cb.append((s2, s3, "05,10", "05,11", "CB: D2 rano -> D3 rano"))
            if mapa[s4] == "WOLNE":
                w_cb.append((s3, s3, "05,10", "18,23", "CB: D3 rano -> wieczór"))
                w_cb.append((s3, s4, "05,10", "05,11", "CB: D3 rano -> D4 rano"))
            d += timedelta(days=4 if mapa[s4] == "WOLNE" else 3)
            continue
        elif mapa[s1] == "PRACA" and ((d - kotwica).days % 8 == 0):
            w_rob.append((s1, s4, None, None, "DNI ROBOCZE"))
        d += timedelta(days=1)
    return w_dlugie, w_cb, w_rob, wydarzenia

def generuj_okna_wakacyjne(wybrane_miesiace=None):
    """Wykrywa w Kalendarzu Google / grafiku dłuższe bloki wolnego (7–14 dni) pod wyjazdy wakacyjne."""
    wd, _, _, _ = generuj_okna(wybrane_miesiace or ["ALL"])
    okna_wak = []
    from datetime import datetime, timedelta
    dni_wolne = set()
    for w, pw, _, _, _ in wd:
        d1 = datetime.strptime(w, "%Y-%m-%d").date()
        d2 = datetime.strptime(pw, "%Y-%m-%d").date()
        cur = d1
        while cur <= d2:
            dni_wolne.add(cur)
            cur += timedelta(days=1)
    posortowane = sorted(dni_wolne)
    if not posortowane:
        return []
    start_bloku = prev = posortowane[0]
    for d in posortowane[1:] + [None]:
        if d is not None and (d - prev).days == 1:
            prev = d
        else:
            dlugosc = (prev - start_bloku).days + 1
            if dlugosc >= 6:
                okna_wak.append((start_bloku.strftime("%Y-%m-%d"), prev.strftime("%Y-%m-%d"), "", "", f"Urlop ({dlugosc} dni)"))
            if d is not None:
                start_bloku = prev = d
    mies_done = set()
    for w, _, _, _, _ in wd:
        ym = w[:7]
        if ym in mies_done: continue
        d_start = datetime.strptime(w, "%Y-%m-%d").date()
        if d_start.day < 8: continue
        mies_done.add(ym)
        for dni_u in (7, 10):
            d_end = d_start + timedelta(days=dni_u)
            okna_wak.append((d_start.strftime("%Y-%m-%d"), d_end.strftime("%Y-%m-%d"), "", "", f"Urlop ({dni_u} dni)"))
    return okna_wak
