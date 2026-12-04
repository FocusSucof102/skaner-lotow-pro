"""
Moduł: tg_commands.py
Opis: Odbiera komendy wysłane przez użytkownika na Telegramie (/status, /skan, /szukaj, /raport)
      i wykonuje odpowiednie akcje w chmurze GitHub Actions (bez zużywania minut z puli prywatnej).
"""
import os, sys, json
import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from api_client import pobierz_saldo_tokenow
from auto_weekly_scan import uruchom_automat_tygodniowy

TG_TOKEN = os.environ.get("TELEGRAM_TOKEN") or ""
TG_CHAT_ID = str(os.environ.get("TELEGRAM_CHAT_ID") or "")
PAGES_URL = os.environ.get("GITHUB_PAGES_URL") or ("https://focussucof102." + "github.io/skaner-lotow-pro/")
OFFSET_FILE = "tg_offset.txt"


def wyslij_odp(tekst, z_przyciskiem=False):
    if not TG_TOKEN or not TG_CHAT_ID:
        return
    u = "https://api." + "telegram.org/bot" + TG_TOKEN + "/sendMessage"
    data = {"chat_id": TG_CHAT_ID, "text": tekst, "parse_mode": "HTML"}
    if z_przyciskiem:
        data["reply_markup"] = json.dumps({"inline_keyboard": [[{"text": "🌐 Otwórz raport w Chrome", "url": PAGES_URL}]]})
    try:
        requests.post(u, data=data, timeout=15)
    except Exception:
        pass


def sprawdz_komendy():
    if not TG_TOKEN or not TG_CHAT_ID:
        return
    offset = 0
    if os.path.exists(OFFSET_FILE):
        try:
            offset = int(open(OFFSET_FILE).read().strip())
        except Exception:
            offset = 0

    u = "https://api." + "telegram.org/bot" + TG_TOKEN + "/getUpdates"
    try:
        resp = requests.get(u, params={"offset": offset + 1, "timeout": 5}, timeout=15).json()
    except Exception:
        return

    nowy_offset = offset
    for upd in resp.get("result", []):
        uid = upd.get("update_id", 0)
        if uid > nowy_offset:
            nowy_offset = uid
        msg = upd.get("message", {})
        if str(msg.get("chat", {}).get("id", "")) != TG_CHAT_ID:
            continue
        txt = (msg.get("text") or "").strip()
        cmd = txt.lower()

        if cmd in ["/status", "/tokeny", "status"]:
            s = pobierz_saldo_tokenow()
            wyslij_odp(
                f"✅ <b>System aktywny w chmurze!</b>\n"
                f"📊 Kredyty API: <b>{s['pozostalo']} / {s['limit']}</b>\n"
                f"🤖 Pula automatu: <b>{s['pula_automat']}</b> | 🙋 Rezerwa ręczna: <b>{s['rezerwa_reczna']}</b>\n\n"
                f"Dostępne komendy:\n• <code>/skan</code> — uruchom pełny skan teraz\n• <code>/raport</code> — link do strony WWW",
                z_przyciskiem=True
            )
        elif cmd in ["/raport", "raport"]:
            wyslij_odp("🌐 Kliknij poniżej, aby otworzyć aktualny raport podróży:", z_przyciskiem=True)
        elif cmd in ["/skan", "skan"]:
            wyslij_odp("⏳ Uruchamiam ręczne skanowanie połączeń na Twoje żądanie...")
            uruchom_automat_tygodniowy()

    if nowy_offset > offset:
        open(OFFSET_FILE, "w").write(str(nowy_offset))


if __name__ == "__main__":
    sprawdz_komendy()
