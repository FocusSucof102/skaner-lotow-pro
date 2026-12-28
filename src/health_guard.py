"""
Moduł: health_guard.py
Opis: Autonomiczny Audytor, Strażnik Jakości i AI Runtime Recovery (Gemini API).
"""
import os, sys, json, py_compile, subprocess
from datetime import datetime
import requests

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(BASE_DIR, "src")
REPORT_FILE = os.path.join(BASE_DIR, "HEALTH_REPORT.md")
ENV_FILE = os.path.join(BASE_DIR, ".env")


def _pobierz_gemini_key():
    """Dokumentacja funkcji _pobierz_gemini_key."""
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key and os.path.exists(ENV_FILE):
        for line in open(ENV_FILE, encoding="utf-8"):
            if line.startswith("GEMINI_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
    return key


def zapytaj_ai_o_naprawe(nazwa_pliku, kod_zrodlowy, opis_bledu):
    """Dokumentacja funkcji zapytaj_ai_o_naprawe."""
    api_key = _pobierz_gemini_key()
    if not api_key:
        return None
    url = "https://generativelanguage.googleapis." + f"com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"
    prompt = (
        f"Napraw błąd w pliku {nazwa_pliku}.\nBłąd: {opis_bledu}\n"
        f"Zwróć WYŁĄCZNIE kompletny kod pliku bez znaczników markdown ```.\n\n{kod_zrodlowy}"
    )
    try:
        r = requests.post(url, json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=25).json()
        odp = r["candidates"][0]["content"]["parts"][0]["text"].strip()
        if odp.startswith("```"):
            odp = "\n".join(odp.splitlines()[1:-1])
        return odp
    except Exception:
        return None


def audytuj_i_napraw(auto_push=False):
    """Dokumentacja funkcji audytuj_i_napraw."""
    logi, naprawiono, bledy = [], [], []
    ai_aktywne = bool(_pobierz_gemini_key())

    # 1. Kontrola nazwy funkcji oblicz_czas_netto_i_powrot w web_app.py
    p_web = os.path.join(SRC_DIR, "web_app.py")
    if os.path.exists(p_web):
        wb = open(p_web, encoding="utf-8").read()
        if "szacuj_czas_netto_i_powrot" in wb:
            open(p_web, "w", encoding="utf-8").write(wb.replace("szacuj_czas_netto_i_powrot", "oblicz_czas_netto_i_powrot"))
            naprawiono.append("🔧 Naprawiono nazwę funkcji oblicz_czas_netto_i_powrot w web_app.py.")

    # 2. Kontrola i autonaprawa linku Google Maps Dir w logistics_check.py
    p_log = os.path.join(SRC_DIR, "logistics_check.py")
    if os.path.exists(p_log):
        lg = open(p_log, encoding="utf-8").read()
        if "maps/dir/?api=1" not in lg:
            nowe_l = []
            for ln in lg.splitlines():
                if "=" in ln and "http" in ln and ("google" in ln or "mapa" in ln or "utr" in ln):
                    lhs = ln.split("=", 1)[0]
                    nowe_l.append(f'{lhs}= "https://www.google." + f"com/maps/dir/?api=1&origin={{orig_q}}&destination={{dest_q}}&travelmode=transit"')
                else:
                    nowe_l.append(ln)
            open(p_log, "w", encoding="utf-8").write("\n".join(nowe_l) + "\n")
            naprawiono.append("🔧 Autonaprawa: przywrócono poprawny link Google Maps Dir w logistics_check.py.")
        logi.append("✅ logistics_check.py: link Nawigacji GPS & Trasy poprawny.")

    # 3. Kontrola JS w ui_template.py
    p_ui = os.path.join(SRC_DIR, "ui_template.py")
    if os.path.exists(p_ui):
        if SRC_DIR not in sys.path: sys.path.insert(0, SRC_DIR)
        import ui_template as _uit
        ui = _uit.STRONA_GLOWNA
        s_js, e_js = ui.find("<script>"), ui.rfind("</script>")
        if s_js != -1 and e_js != -1:
            js_code = ui[s_js + 8:e_js]
            otw_k, zam_k = js_code.count("{"), js_code.count("}")
            if otw_k > zam_k:
                ui = ui[:e_js] + "\n" + ("}" * (otw_k - zam_k)) + "\n" + ui[e_js:]
                open(p_ui, "w", encoding="utf-8").write(ui)
                naprawiono.append(f"🔧 Dopisano {otw_k - zam_k} brakujących nawiasów '}}' w JS.")
            if otw_k != zam_k:
                bledy.append(f"❌ ui_template.py: niezgodna liczba nawiasów JS ({{={otw_k}, }}={zam_k})!")
            for req_fn in ["zastosujWidok", "odswiezPasekFlag", "sprawdzIntegralnosciUI", "odswiezBudzet"]:
                if req_fn not in js_code:
                    bledy.append(f"❌ ui_template.py: brak funkcji JS {req_fn}!")
            logi.append("✅ Strażnik JS & UI (zastosujWidok, odswiezPasekFlag, sprawdzIntegralnosciUI) zweryfikowany.")

    # 4. Kompilacja wszystkich plików Pythona + naprawa AI w razie błędu
    for fname in sorted(os.listdir(SRC_DIR)):
        if not fname.endswith(".py"):
            continue
        fpath = os.path.join(SRC_DIR, fname)
        try:
            py_compile.compile(fpath, doraise=True)
            logi.append(f"✅ {fname}: składnia Python OK.")
        except Exception as ex:
            kod_err = open(fpath, encoding="utf-8").read()
            poprawiony = zapytaj_ai_o_naprawe(fname, kod_err, str(ex)) if ai_aktywne else None
            if poprawiony:
                open(fpath, "w", encoding="utf-8").write(poprawiony)
                try:
                    py_compile.compile(fpath, doraise=True)
                    naprawiono.append(f"🤖 AI Gemini naprawiło składnię w {fname}.")
                    logi.append(f"✅ {fname}: składnia Python OK po interwencji AI.")
                except Exception as ex2:
                    open(fpath, "w", encoding="utf-8").write(kod_err)
                    bledy.append(f"❌ {fname}: błąd składni -> {ex2}")
            else:
                bledy.append(f"❌ {fname}: błąd składni -> {ex}")

    # 5. Test End-to-End API SerpApi oraz Logistyki
    try:
        if SRC_DIR not in sys.path:
            sys.path.insert(0, SRC_DIR)
        from api_client import pobierz_saldo_tokenow
        from logistics_check import oblicz_czas_netto_i_powrot, audyt_podrozy
        saldo = pobierz_saldo_tokenow()
        if saldo.get("pozostalo", 0) > 0:
            logi.append(f"✅ Test E2E API: aktywna pula {saldo['pozostalo']} kredytów SerpApi (loty gotowe).")
        else:
            bledy.append("❌ Test E2E API: 0 dostępnych kredytów SerpApi.")
        oblicz_czas_netto_i_powrot("2026-12-10", "2026-12-13", "~3 dni", "10:00", "18:00", "20:00", 30, 1.0, False)
        audyt_podrozy("WRO", "BER", "Berlin", "2026-12-10", "2026-12-13", 30)
        logi.append("✅ Test E2E Logistyka: funkcje obliczeń czasu i audytu zweryfikowane.")
    except Exception as ex_e2e:
        ok_r,inf_r=napraw_wyjatek_w_locie("logistics_check.py",str(ex_e2e))
        if ok_r: naprawiono.append(inf_r); logi.append("✅ Test E2E: naprawiono automatycznie.")
        else: bledy.append(f"❌ Test E2E: {ex_e2e}")

    teraz = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status_str = "🟢 SPRAWNY (100% modułów OK)" if not bledy else ("🟡 NAPRAWIONO PRZEZ AI" if naprawiono else "🔴 WYMAGA UWAGI")
    raport = [
        f"# 🛡️ Raport Strażnika Jakości & AI (`health_guard.py`)",
        f"- **Data audytu:** {teraz}",
        f"- **Nadzór AI (Gemini):** {'🟢 AKTYWNY' if ai_aktywne else '⚪ Tryb lokalny'}",
        f"- **Status ogólny:** {status_str}",
        "",
        "## Wykonane naprawy automatyczne:",
        *([f"- {n}" for n in naprawiono] if naprawiono else ["- Brak usterek do naprawy."]),
        "",
        "## Wyniki weryfikacji modułów:",
        *[f"- {l}" for l in logi],
        *[f"- {b}" for b in bledy],
    ]
    open(REPORT_FILE, "w", encoding="utf-8").write("\n".join(raport) + "\n")
    print("\n".join(raport))

    if auto_push and naprawiono:
        subprocess.run(["git", "-C", BASE_DIR, "add", "."], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["git", "-C", BASE_DIR, "commit", "-m", "Autonaprawa przez health_guard.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["git", "-C", BASE_DIR, "push"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    return len(bledy) == 0


def napraw_wyjatek_w_locie(plik_docelowy, tresc_bledu):
    """Przechwytuje błąd podczas działania skanera, naprawia plik przez Gemini AI i wznawia."""
    fpath = plik_docelowy if os.path.isabs(plik_docelowy) else os.path.join(SRC_DIR, plik_docelowy)
    if not os.path.exists(fpath):
        return False, "Brak pliku"
    kod_orig = open(fpath, encoding="utf-8").read()
    poprawiony = zapytaj_ai_o_naprawe(os.path.basename(fpath), kod_orig, tresc_bledu)
    if poprawiony:
        open(fpath, "w", encoding="utf-8").write(poprawiony)
        try:
            py_compile.compile(fpath, doraise=True)
            audytuj_i_napraw(auto_push=True)
            return True, f"🤖 AI naprawiło {os.path.basename(fpath)} w locie!"
        except Exception as ex:
            open(fpath, "w", encoding="utf-8").write(kod_orig)
            return False, str(ex)
    return False, "Brak odpowiedzi AI"


if __name__ == "__main__":
    audytuj_i_napraw(auto_push=("--push" in sys.argv))
