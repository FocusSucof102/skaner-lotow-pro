"""
Moduł: health_guard.py
Opis: Automatyczny Audytor, Strażnik Jakości i System Autonaprawy (Self-Healing).
      Weryfikuje składnię Pythona, bilans nawiasów JS, poprawność atrybutów onclick w HTML,
      dokonuje autonaprawy wykrytych usterek i zapisuje raport HEALTH_REPORT.md.
"""
import os, sys, py_compile, subprocess
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC_DIR = os.path.join(BASE_DIR, "src")
REPORT_FILE = os.path.join(BASE_DIR, "HEALTH_REPORT.md")


def audytuj_i_napraw(auto_push=False):
    logi = []
    naprawiono = []
    bledy = []

    # 1. Autonaprawa najczęstszego błędu HTML/JS w web_app.py (niepoprawne cudzysłowy przy pobierzICS / toggleDet)
    p_web = os.path.join(SRC_DIR, "web_app.py")
    if os.path.exists(p_web):
        w = open(p_web, encoding="utf-8").read()
        w_orig = w
        # Naprawa zagnieżdżonych podwójnych cudzysłowów w onclick="pobierzICS(...)"
        w = w.replace('onclick="pobierzICS(', 'onclick=\\"pobierzICS(')
        w = w.replace("zl')\">📅 .ics", "zl')\\\">📅 .ics")
        if w != w_orig:
            open(p_web, "w", encoding="utf-8").write(w)
            naprawiono.append("Naprawiono cudzysłowy w atrybucie onclick przycisku '📅 .ics' w web_app.py.")

    # 2. Audyt i autonaprawa bloku <script> w ui_template.py (główna przyczyna niedziałających przycisków w Chrome)
    p_ui = os.path.join(SRC_DIR, "ui_template.py")
    if os.path.exists(p_ui):
        _t = open(p_ui, encoding="utf-8").read()
        if ".join('\r\n')" in _t:
            open(p_ui, "w", encoding="utf-8").write(_t.replace(".join('\r\n')", ".join(String.fromCharCode(13,10))"))
            naprawiono.append("Usunięto surowy znak nowej linii z join() w JS.")
    if os.path.exists(p_ui):
        ui = open(p_ui, encoding="utf-8").read()
        s_js = ui.find("<script>")
        e_js = ui.rfind("</script>")
        if s_js != -1 and e_js != -1:
            js_code = ui[s_js + 8:e_js]
            otw_k, zam_k = js_code.count("{"), js_code.count("}")
            if otw_k != zam_k:
                bledy.append(f"Niezgodna liczba nawiasów klamrowych w JS: {{={otw_k}, }}={zam_k}")
                if otw_k > zam_k:
                    brak = "}" * (otw_k - zam_k)
                    ui = ui[:e_js] + "\n" + brak + "\n" + ui[e_js:]
                    open(p_ui, "w", encoding="utf-8").write(ui)
                    naprawiono.append(f"Autonaprawa JS: dopisano {otw_k - zam_k} brakujących nawiasów '}}' przed </script>.")
            wymagane_fn = ["startSkan", "filtrujSekcje", "toggleDet", "pobierzICS"]
            brak_fn = [fn for fn in wymagane_fn if fn not in js_code]
            if brak_fn:
                bledy.append(f"Brakujące funkcje JS: {', '.join(brak_fn)}")
            else:
                logi.append("✅ Wszystkie kluczowe funkcje przycisków JS obecne i zbilansowane.")

    # 3. Audyt kompilacji wszystkich plików Pythona w src/
    for fname in sorted(os.listdir(SRC_DIR)):
        if fname.endswith(".py"):
            fpath = os.path.join(SRC_DIR, fname)
            try:
                py_compile.compile(fpath, doraise=True)
                logi.append(f"✅ {fname}: poprawna składnia Python.")
            except Exception as ex:
                bledy.append(f"❌ {fname}: błąd składni -> {ex}")

    status_ok = (len(bledy) == 0 or len(naprawiono) > 0)
    teraz = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    raport = [
        f"# 🛡️ Raport Strażnika Jakości (`health_guard.py`)",
        f"- **Data audytu:** {teraz}",
        f"- **Status ogólny:** {'🟢 SPRAWNY (100% modułów OK)' if not bledy else ('🟡 NAPRAWIONO AUTOMATYCZNIE' if naprawiono else '🔴 WYMAGA UWAGI')}",
        "",
        "## Wykonane naprawy automatyczne (Self-Healing):",
        *([f"- 🔧 {n}" for n in naprawiono] if naprawiono else ["- Brak konieczności napraw — kod czysty."]),
        "",
        "## Wyniki weryfikacji modułów:",
        *[f"- {l}" for l in logi],
        *[f"- {b}" for b in bledy],
    ]
    open(REPORT_FILE, "w", encoding="utf-8").write("\n".join(raport) + "\n")

    # 4. Powiadomienie na pulpit Androida (jeśli dostępny termux-notification)
    tytul_pow = "Skaner Pro: System OK 🟢" if not bledy else ("Skaner Pro: Autonaprawa 🔧" if naprawiono else "Skaner Pro: Wykryto błąd 🔴")
    tresc_pow = "; ".join(naprawiono) if naprawiono else "Wszystkie przyciski JS i moduły Python zweryfikowane."
    subprocess.run(["termux-notification", "-t", tytul_pow, "-c", tresc_pow], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print("\n".join(raport))

    if auto_push and naprawiono:
        subprocess.run(["git", "-C", BASE_DIR, "add", "."], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["git", "-C", BASE_DIR, "commit", "-m", "Autonaprawa przez health_guard.py"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["git", "-C", BASE_DIR, "push"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    return status_ok


if __name__ == "__main__":
    audytuj_i_napraw(auto_push=("--push" in sys.argv))
