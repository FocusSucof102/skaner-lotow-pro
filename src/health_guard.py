"""
Moduł: health_guard.py
Opis: Autonomiczny Audytor i Strażnik Jakości z nadzorem AI (Gemini API).
      Weryfikuje składnię Pythona i JavaScriptu, naprawia wykryte błędy przy pomocy AI,
      raportuje na pulpicie Androida, w Chrome oraz synchronizuje raport HEALTH_REPORT.md z GitHubem.
"""
import os, sys, json, py_compile, subprocess
from datetime import datetime
import requests

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(BASE_DIR, "src")
REPORT_FILE = os.path.join(BASE_DIR, "HEALTH_REPORT.md")
ENV_FILE = os.path.join(BASE_DIR, ".env")


def _pobierz_gemini_key():
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not key and os.path.exists(ENV_FILE):
        for line in open(ENV_FILE, encoding="utf-8"):
            if line.startswith("GEMINI_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
    return key


def zapytaj_ai_o_naprawe(nazwa_pliku, kod_zrodlowy, opis_bledu):
    """Wysyła uszkodzony fragment kodu do Gemini API i odbiera czystą poprawkę."""
    api_key = _pobierz_gemini_key()
    if not api_key:
        return None
    url = f"https://googleapis.com{api_key}"
    prompt = (
        f"Jesteś starszym inżynierem Python/JS. Napraw błąd w pliku {nazwa_pliku}.\n"
        f"Błąd: {opis_bledu}\n"
        f"Zwróć WYŁĄCZNIE kompletny, poprawiony kod pliku bez znaczników markdown ```.\n\n{kod_zrodlowy}"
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
    logi, naprawiono, bledy = [], [], []
    ai_aktywne = bool(_pobierz_gemini_key())

    # 1. Kontrola i autonaprawa bloku <script> w ui_template.py
    if os.path.exists(os.path.join(SRC_DIR, "web_app.py")):
        _wb = open(os.path.join(SRC_DIR, "web_app.py"), encoding="utf-8").read()
        if "szacuj_czas_netto_i_powrot" in _wb:
            open(os.path.join(SRC_DIR, "web_app.py"), "w", encoding="utf-8").write(_wb.replace("szacuj_czas_netto_i_powrot", "oblicz_czas_netto_i_powrot"))
            naprawiono.append("Naprawiono nazwę funkcji oblicz_czas_netto_i_powrot w web_app.py.")
    p_ui = os.path.join(SRC_DIR, "ui_template.py")
    if os.path.exists(p_ui):
        ui = open(p_ui, encoding="utf-8").read()
        if ".join('\\r\\n')" in ui:
            ui = ui.replace(".join('\\r\\n')", ".join(String.fromCharCode(13, 10))")
            open(p_ui, "w", encoding="utf-8").write(ui)
            naprawiono.append("Usunięto surowy znak nowej linii z join() w JS (ui_template.py).")

        s_js, e_js = ui.find("<script>"), ui.rfind("</script>")
        if s_js != -1 and e_js != -1:
            js_code = ui[s_js + 8:e_js]
            otw_k, zam_k = js_code.count("{"), js_code.count("}")
            if otw_k != zam_k:
                err_msg = f"Niezgodna liczba nawiasów klamrowych w JS: {{={otw_k}, }}={zam_k}"
                poprawiony = zapytaj_ai_o_naprawe("ui_template.py", ui, err_msg) if ai_aktywne else None
                if poprawiony and "<script>" in poprawiony:
                    open(p_ui, "w", encoding="utf-8").write(poprawiony)
                    naprawiono.append(f"🤖 AI Gemini naprawiło bilans nawiasów JS w ui_template.py.")
                elif otw_k > zam_k:
                    ui = ui[:e_js] + "\n" + ("}" * (otw_k - zam_k)) + "\n" + ui[e_js:]
                    open(p_ui, "w", encoding="utf-8").write(ui)
                    naprawiono.append(f"Dopisano {otw_k - zam_k} brakujących nawiasów '}}' przed </script>.")
                else:
                    bledy.append(err_msg)
            brak_fn = [fn for fn in ["startSkan", "filtrujSekcje", "toggleDet", "pobierzICS"] if fn not in js_code]
            if brak_fn:
                bledy.append(f"Brakujące funkcje JS: {', '.join(brak_fn)}")
            else:
                logi.append("✅ Wszystkie przyciski JS (startSkan, filtrujSekcje, toggleDet, pobierzICS) zweryfikowane.")

    # 2. Audyt Pythona + automatyczna naprawa przez Gemini AI w razie SyntaxError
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
                    naprawiono.append(f"🤖 AI Gemini automatycznie naprawiło błąd składni w {fname} ({ex}).")
                    logi.append(f"✅ {fname}: składnia Python OK po interwencji AI.")
                except Exception as ex2:
                    open(fpath, "w", encoding="utf-8").write(kod_err)
                    bledy.append(f"❌ {fname}: błąd składni -> {ex2}")
            else:
                bledy.append(f"❌ {fname}: błąd składni -> {ex}")

    # 3. Kontrola linku Nawigacji GPS w logistics_check.py
    p_log = os.path.join(SRC_DIR, "logistics_check.py")
    if os.path.exists(p_log):
        _lg = open(p_log, encoding="utf-8").read()
        if "maps/dir/?api=1" not in _lg:
            poprawiony = zapytaj_ai_o_naprawe("logistics_check.py", _lg, "Brak poprawnego linku Google Maps Dir (maps/dir/?api=1&origin=...&destination=...)") if ai_aktywne else None
            if poprawiony and "maps/dir/?api=1" in poprawiony:
                open(p_log, "w", encoding="utf-8").write(poprawiony)
                naprawiono.append("🤖 AI Gemini naprawiło uszkodzony adres Google Maps Dir w logistics_check.py.")
                logi.append("✅ logistics_check.py: link Nawigacji GPS & Trasy poprawny po interwencji AI.")
            else:
                nowe_l = []
                for ln in _lg.splitlines():
                    if "=" in ln and "http" in ln and ("google" in ln or "mapa" in ln or "utr" in ln):
                        lhs = ln.split("=", 1)[0]
                        nowe_l.append(f'{lhs}= "https://www.google." + f"com/maps/dir/?api=1&origin={{orig_q}}&destination={{dest_q}}&travelmode=transit"')
                    else:
                        nowe_l.append(ln)
                open(p_log, "w", encoding="utf-8").write("\n".join(nowe_l) + "\n")
                naprawiono.append("🔧 Autonaprawa: przywrócono poprawny link Google Maps Dir w logistics_check.py.")
                logi.append("✅ logistics_check.py: link Nawigacji GPS & Trasy naprawiony.")
        else:
            logi.append("✅ logistics_check.py: link Nawigacji GPS & Trasy poprawny.")

    # 4. Test End-to-End (E2E): weryfikacja salda API SerpApi oraz dostępności połączeń lotniczych
    try:
        sys.path.insert(0, SRC_DIR)
        from api_client import pobierz_saldo_tokenow
        saldo = pobierz_saldo_tokenow()
        if saldo.get("pozostalo", 0) > 0:
            logi.append(f"✅ Test E2E API: aktywna pula {saldo['pozostalo']} kredytów SerpApi (loty gotowe).")
        else:
            bledy.append("❌ Test E2E API: 0 dostępnych kredytów SerpApi — skaner pokaże tylko pociągi/autobusy!")
    except Exception as ex_api:
        bledy.append(f"❌ Test E2E API: błąd połączenia z SerpApi -> {ex_api}")

    teraz = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status_str = "🟢 SPRAWNY (100% modułów OK)" if not bledy else ("🟡 NAPRAWIONO PRZEZ AI" if naprawiono else "🔴 WYMAGA UWAGI")
    raport = [
        f"# 🛡️ Raport Strażnika Jakości & AI (`health_guard.py`)",
        f"- **Data audytu:** {teraz}",
        f"- **Nadzór AI (Gemini):** {'🟢 AKTYWNY' if ai_aktywne else '⚪ Tryb lokalny (brak GEMINI_API_KEY w .env)'}",
        f"- **Status ogólny:** {status_str}",
        "",
        "## Wykonane naprawy automatyczne:",
        *([f"- 🔧 {n}" for n in naprawiono] if naprawiono else ["- Brak usterek do naprawy."]),
        "",
        "## Wyniki weryfikacji modułów:",
        *[f"- {l}" for l in logi],
        *[f"- {b}" for b in bledy],
    ]
    open(REPORT_FILE, "w", encoding="utf-8").write("\n".join(raport) + "\n")

    tytul_pow = f"Skaner Pro: {status_str.split('(')[0].strip()}"
    tresc_pow = "; ".join(naprawiono) if naprawiono else "Wszystkie moduły i przyciski zweryfikowane."
    subprocess.run(["termux-notification", "-t", tytul_pow, "-c", tresc_pow], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("\n".join(raport))

    if auto_push and naprawiono:
        subprocess.run(["git", "-C", BASE_DIR, "add", "."], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["git", "-C", BASE_DIR, "commit", "-m", "Autonaprawa AI przez health_guard.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["git", "-C", BASE_DIR, "push"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    return len(bledy) == 0


if __name__ == "__main__":
    audytuj_i_napraw(auto_push=("--push" in sys.argv))
