"""
Moduł: telegram_bot.py
Opis: Wysyła cotygodniowe podsumowanie najlepszych okazji lotniczych i kolejowych
      na komunikator Telegram wraz z przyciskiem otwierającym pełny raport na GitHub Pages w Chrome.
"""
import os
import json
import requests

TG_TOKEN = os.environ.get("TELEGRAM_TOKEN") or ""
TG_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID") or ""
PAGES_URL = os.environ.get("GITHUB_PAGES_URL") or "https://focussucof102.github.io/skaner-lotow-pro/"


def wyslij_powiadomienie_telegram(oferty, saldo_info):
    """Formatuje wiadomość z top okazjami i wysyła ją przez Telegram Bot API."""
    if not TG_TOKEN or not TG_CHAT_ID:
        print("[Telegram] Brak TELEGRAM_TOKEN lub TELEGRAM_CHAT_ID - pomijam wysyłkę.")
        return

    linie = ["✈️ <b>Cotygodniowy Raport Podróży</b>\n"]
    if not oferty:
        linie.append("Brak nowych ofert poniżej założonego budżetu w tym tygodniu.")
    else:
        linie.append(f"Znaleziono <b>{len(oferty)}</b> okazji! Top 8 najtańszych:\n")
        for o in oferty[:8]:
            linie.append(
                f"• <b>{o['start']} ➔ {o['flaga']} {o['cel']}</b>\n"
                f"  📅 {o['wylot']} / {o['powrot']} ({o['et']})\n"
                f"  💰 <b>{o['razem']} zł</b> (bilet {o['cena']} zł) • {o['linia']}"
            )

    linie.append(f"\n📊 Pozostałe kredyty API: <b>{saldo_info.get('pozostalo', 0)}/{saldo_info.get('limit', 250)}</b> (rezerwa ręczna: {saldo_info.get('rezerwa_reczna', 90)})")
    tekst = "\n".join(linie)

    payload = {
        "chat_id": TG_CHAT_ID,
        "text": tekst,
        "parse_mode": "HTML",
        "reply_markup": json.dumps({
            "inline_keyboard": [[{"text": "🌐 Otwórz pełny raport w Chrome", "url": PAGES_URL}]]
        })
    }
    try:
        r = requests.post(f"https://api." + "telegram.org/bot" + TG_TOKEN + "/sendMessage", data=payload, timeout=15)
        print(f"[Telegram] Status wysyłki: {r.status_code}")
    except Exception as e:
        print(f"[Telegram] Błąd wysyłki: {e}")
