import os
_ep = "/data/data/com.termux/files/home/loty_pro/.env"
if os.path.exists(_ep):
    for _l in open(_ep, encoding="utf-8"):
        if "=" in _l and not _l.strip().startswith("#"):
            _k, _v = _l.strip().split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))
import config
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
PAGES_URL = os.environ.get("GITHUB_PAGES_URL") or ("https://OMNIA-NODE-01." + "github.io/skaner-lotow-pro/")
OFFSET_FILE = "/data/data/com.termux/files/home/loty_pro/tg_offset.txt"



# === ZRZUTY EKOSYSTEMU DO DOWNLOAD I TELEGRAM ===

def wyslij_menu_zrzutow():
    """Dokumentacja funkcji wyslij_menu_zrzutow."""
    if not TG_TOKEN or not TG_CHAT_ID: return
    kb = {"keyboard": [[{"text": "📦 Zrzut Całości"}, {"text": "₿ Zrzut Crypto"}], [{"text": "⚛ Zrzut Genesis"}, {"text": "🧭 Zrzut Viator"}]], "resize_keyboard": True}
    requests.post(f"https://api." + "telegram.org/bot" + TG_TOKEN + "/sendMessage", data={"chat_id": TG_CHAT_ID, "text": "📂 <b>Panel Zrzutów Kodu (zapisuje w Download + wysyła .txt):</b>", "parse_mode": "HTML", "reply_markup": json.dumps(kb)}, timeout=15)

def obsluz_zrzut_ekosystemu(cmd_txt):
    """Dokumentacja funkcji obsluz_zrzut_ekosystemu."""
    import subprocess
    c = cmd_txt.lower().strip()
    mode = None
    if "zrzut_wszystko" in c or "zrzut ca" in c or c == "/zrzut": mode = "all"
    elif "zrzut_crypto" in c or "zrzut crypto" in c: mode = "crypto"
    elif "zrzut_genesis" in c or "zrzut genesis" in c: mode = "genesis"
    elif "zrzut_viator" in c or "zrzut loty" in c: mode = "viator"
    if mode:
        wyslij_odp(f"⏳ Generuję zrzut <b>{mode.upper()}</b> do folderu Download i wysyłam plik...")
        subprocess.Popen(["python3", os.path.expanduser("~/zrzut_projektow.py"), mode])
        return True
    return False

def wyslij_odp(tekst, z_przyciskiem=False):
    """Dokumentacja funkcji wyslij_odp."""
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



def wyslij_zrzut_kodu():
    """Dokumentacja funkcji wyslij_zrzut_kodu."""
    import glob, subprocess
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    from datetime import datetime as _dt
    fname = f"loty_pro_pelny_zrzut_{_dt.now().strftime('%Y-%m-%d_%H%M')}.txt"
    out = os.path.join(BASE_DIR, fname)
    with open(out, "w", encoding="utf-8") as f:
        f.write("=== OSTATNIE ZMIANY (GIT LOG) ===\n")
        f.write(subprocess.getoutput(f"git -C {BASE_DIR} log -n 20 --oneline") + "\n\n")
        f.write("=== STRUKTURA PLIKÓW ===\n")
        f.write(subprocess.getoutput(f"ls -lh {BASE_DIR} {BASE_DIR}/src {BASE_DIR}/docs") + "\n\n")
        for path in sorted(glob.glob(os.path.join(BASE_DIR, "src", "*.py"))):
            f.write(f"\n{'='*60}\nPLIK: {os.path.basename(path)}\n{'='*60}\n")
            f.write(open(path, encoding="utf-8").read() + "\n")
        idx = os.path.join(BASE_DIR, "docs", "index.html")
        if os.path.exists(idx):
            f.write(f"\n{'='*60}\nPLIK: docs/index.html (pierwsze 4000 znaków)\n{'='*60}\n")
            f.write(open(idx, encoding="utf-8").read()[:4000] + "\n")
    u = "https://api." + "telegram.org/bot" + TG_TOKEN + "/sendDocument"
    kb = json.dumps({"keyboard": [[{"text": "📊 Status"}, {"text": "🌐 Raport"}], [{"text": "🔍 Skanuj"}, {"text": "⏹ Stop Skan"}], [{"text": "📦 Zrzut kodu (.txt)"}, {"text": "🧪 Audyt danych"}]], "resize_keyboard": True})
    try: import shutil; shutil.copy2(out, "/storage/emulated/0/Download/" + fname)
    except Exception: pass
    with open(out, "rb") as doc:
        requests.post(u, data={"chat_id": TG_CHAT_ID, "caption": "📦 Pełny zrzut kodu i historii zmian (bez kluczy API)", "reply_markup": kb}, files={"document": doc}, timeout=30)

def sprawdz_komendy():
    """Dokumentacja funkcji sprawdz_komendy."""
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
            open(OFFSET_FILE, "w").write(str(nowy_offset))
        msg = upd.get("message", {})
        if str(msg.get("chat", {}).get("id", "")) != TG_CHAT_ID:
            continue
        txt = (msg.get("text") or "").strip()
        cmd = txt.lower()

        if cmd in ["/status", "/tokeny", "status", "📊 status"]:
            s = pobierz_saldo_tokenow()
            wyslij_odp(
                f"✅ <b>System aktywny w chmurze!</b>\n"
                f"📊 Kredyty API: <b>{s['pozostalo']} / {s['limit']}</b>\n"
                f"🤖 Pula automatu: <b>{s['pula_automat']}</b> | 🙋 Rezerwa ręczna: <b>{s['rezerwa_reczna']}</b>\n\n"
                f"Dostępne komendy:\n• <code>/skan</code> — uruchom pełny skan teraz\n• <code>/raport</code> — link do strony WWW",
                z_przyciskiem=True
            )
        elif cmd.startswith("/alerty"):
            af = "/data/data/com.termux/files/home/loty_pro/alerty.json"
            al = json.load(open(af, encoding="utf-8")) if os.path.exists(af) else {}
            txt_a = "\n".join([f"• <b>{k}</b>: poniżej <b>{v} zł</b>" for k, v in al.items()]) or "Brak aktywnych alertów."
            wyslij_odp(f"🔔 <b>Twoje alerty cenowe:</b>\n{txt_a}\n\nDodaj nowy: <code>/alert Malaga 250</code>")
        elif cmd.startswith("/alert "):
            parts = txt.split()
            if len(parts) >= 3 and parts[-1].isdigit():
                cel_a, prog_a = " ".join(parts[1:-1]), int(parts[-1])
                af = "/data/data/com.termux/files/home/loty_pro/alerty.json"
                al = json.load(open(af, encoding="utf-8")) if os.path.exists(af) else {}
                al[cel_a] = prog_a
                json.dump(al, open(af, "w", encoding="utf-8"), ensure_ascii=False)
                wyslij_odp(f"🔔 Ustawiono alert cenowy: <b>{cel_a}</b> poniżej <b>{prog_a} zł</b>!")
            else:
                wyslij_odp("Użycie: <code>/alert Malaga 250</code>")
        elif cmd in ["/raport", "raport", "🌐 raport"]:
            wyslij_odp("🌐 Kliknij poniżej, aby otworzyć aktualny raport podróży:", z_przyciskiem=True)
        elif cmd in ["/audyt", "audyt", "🧪 audyt danych"]:
            from verify_realism import uruchom_audyt_prawdziwosci
            wyslij_odp(uruchom_audyt_prawdziwosci(sprawdz_live_api=True))
        elif cmd in ["/zrzut", "zrzut", "📦 zrzut kodu (.txt)"]:
            wyslij_odp("⏳ Pakuję pełny zrzut kodu Viatora do Pobrane i wysyłam...")
            wyslij_zrzut_kodu()
        elif cmd in ["/stop", "stop", "⏹ stop skan"]:
            open("/data/data/com.termux/files/home/loty_pro/STOP_TG_SCAN", "w").write("1")
            wyslij_odp("🛑 <b>Zatrzymano bieżące skanowanie z Telegrama!</b>")
        elif cmd in ["/skan", "skan", "🔍 skanuj"]:
            wyslij_odp("⏳ Uruchamiam ręczne skanowanie połączeń na Twoje żądanie...")
            uruchom_automat_tygodniowy()

    if nowy_offset > offset:
        open(OFFSET_FILE, "w").write(str(nowy_offset))


if __name__ == "__main__":
    import time
    while True:
        sprawdz_komendy()
        time.sleep(3)
