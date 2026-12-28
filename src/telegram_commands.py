"""
Moduł: telegram_commands.py
Opis: Odbiera i wykonuje komendy wysyłane przez użytkownika na czacie Telegrama
      (/status, /szukaj [kierunek], /raport, /pomoc). Zapamiętuje ostatnie update_id,
      aby nie odpowiadać wielokrotnie na tę samą wiadomość.
"""
import os, sys, json, time
import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import BASE_DIR, API_URL, CACHE_FILE
from geo_data import FLAGI, TRANSFERY_MIASTA, TRASY_LADOWE_WRO
from calendar_sync import generuj_okna
from api_client import pobierz_saldo_tokenow, pobierz_aktywny_klucz, link_przewoznika

TG_TOKEN = os.environ.get("TELEGRAM_TOKEN") or ""
TG_CHAT_ID = str(os.environ.get("TELEGRAM_CHAT_ID") or "")
PAGES_URL = os.environ.get("GITHUB_PAGES_URL") or ("https://focussucof102." + "github.io/skaner-lotow-pro/")
STATE_FILE = os.path.join(BASE_DIR, "tg_state.json")

def wyslij_odpowiedz(tekst, z_przyciskiem=True):
    """Dokumentacja funkcji wyslij_odpowiedz."""
    if not TG_TOKEN or not TG_CHAT_ID: return
    url = "https://api." + "telegram.org/bot" + TG_TOKEN + "/sendMessage"
    payload = {"chat_id": TG_CHAT_ID, "text": tekst, "parse_mode": "HTML"}
    if z_przyciskiem:
        payload["reply_markup"] = json.dumps({"inline_keyboard": [[{"text": "🌐 Otwórz raport w Chrome", "url": PAGES_URL}]]})
    requests.post(url, data=payload, timeout=15)

def szukaj_recznie_tg(filtr_cel="ALL"):
    """Dokumentacja funkcji szukaj_recznie_tg."""
    saldo = pobierz_saldo_tokenow()
    if saldo["pozostalo"] <= 0:
        return "⚠️ Brak wolnych kredytów API (0). Sprawdź połączenia lądowe w raporcie."

    wd, _, _, _ = generuj_okna(["ALL"])
    cf_low = filtr_cel.strip().lower()
    wyniki, uzyto = [], 0
    limit_zap = 8 if cf_low != "all" else 4

    for w, pw, gw, gp, et in wd[:limit_zap]:
        uzyto += 1
        params = {
            "engine": "google_travel_explore", "departure_id": "WRO",
            "arrival_area_id": "/m/02j9z", "outbound_date": w, "return_date": pw,
            "stops": 1, "currency": "PLN", "hl": "pl", "api_key": pobierz_aktywny_klucz()
        }
        if gw: params["outbound_times"] = gw
        if gp: params["return_times"] = gp
        try:
            resp = requests.get(API_URL, params=params, timeout=25).json()
            for it in (resp.get("destinations") or []):
                cena = it.get("flight_price")
                if cena is None or cena > 500: continue
                kod, miasto, kraj = it.get("destination_airport", {}).get("code", ""), it.get("name", "?"), it.get("country", "")
                if cf_low != "all" and cf_low not in f"{kod} {miasto} {kraj}".lower(): continue
                _, _, t_koszt, _ = TRANSFERY_MIASTA.get(kod, (15, 25, 45, []))
                fl = next((v for k, v in FLAGI.items() if k in f"{kraj} {miasto}".lower()), "🌍")
                wyniki.append(f"• <b>WRO ➔ {fl} {kod} {miasto}</b>\n  📅 {w} / {pw} | 💰 <b>{cena+t_koszt} zł</b> (bilet {cena} zł)")
        except Exception:
            continue

    if not wyniki:
        return f"🔍 Sprawdzono {uzyto} najbliższych okien dla: <b>{filtr_cel}</b>. Brak ofert poniżej 500 zł."
    return f"✈️ <b>Wyniki wyszukiwania ({filtr_cel}):</b>\n\n" + "\n".join(wyniki[:10])

def sprawdz_komendy():
    """Dokumentacja funkcji sprawdz_komendy."""
    if not TG_TOKEN or not TG_CHAT_ID: return
    stan = json.load(open(STATE_FILE)) if os.path.exists(STATE_FILE) else {"last_id": 0}
    url = "https://api." + "telegram.org/bot" + TG_TOKEN + "/getUpdates"
    try:
        res = requests.get(url, params={"offset": stan["last_id"] + 1, "timeout": 5}, timeout=12).json()
    except Exception:
        return

    for upd in res.get("result", []):
        stan["last_id"] = max(stan["last_id"], upd["update_id"])
        msg = upd.get("message", {})
        if str(msg.get("chat", {}).get("id")) != TG_CHAT_ID: continue
        txt = (msg.get("text") or "").strip()
        low = txt.lower()

        if low.startswith("/status"):
            s = pobierz_saldo_tokenow()
            wyslij_odpowiedz(f"🟢 <b>System aktywny!</b>\n📊 Kredyty API: <b>{s['pozostalo']}/{s['limit']}</b>\n🤖 Automat: <b>{s['pula_automat']}</b> | 🙋 Rezerwa ręczna: <b>{s['rezerwa_reczna']}</b>")
        elif low.startswith("/szukaj"):
            cel = txt[7:].strip() or "ALL"
            wyslij_odpowiedz(f"⏳ Rozpoczynam wyszukiwanie dla: <b>{cel}</b>...", z_przyciskiem=False)
            wyslij_odpowiedz(szukaj_recznie_tg(cel))
        elif low.startswith("/raport"):
            wyslij_odpowiedz("📄 Kliknij przycisk poniżej, aby otworzyć najnowszą tabelę w Chrome:")
        elif low.startswith("/pomoc") or low.startswith("/start"):
            wyslij_odpowiedz("🤖 <b>Dostępne komendy sterowania:</b>\n• <code>/status</code> — stan systemu i licznik kredytów\n• <code>/szukaj</code> — szybki skan najbliższych okien\n• <code>/szukaj Włochy</code> — szukaj konkretnego kraju/miasta\n• <code>/raport</code> — otwórz pełną tabelę w Chrome")

    json.dump(stan, open(STATE_FILE, "w"))

if __name__ == "__main__":
    sprawdz_komendy()
