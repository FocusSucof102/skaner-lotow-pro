#!/usr/bin/env python3
"""Eksporter calego kodu projektu VIATOR (Aviator) do jednego pliku TXT + czytnik alertow regionow z GENESIS."""
import os, glob, json, subprocess

def check_region_safety(region_name):
    """Sprawdza w szynie GENESIS czy w danym regionie podrozy nie ma zagrozen/strajkow."""
    p = os.path.join(os.path.expanduser("~"), ".ecosystem", "region_safety_bridge.json")
    if os.path.exists(p):
        try:
            d = json.load(open(p, encoding="utf-8")).get("regions", {})
            info = d.get(str(region_name).upper())
            if info and not info.get("safe", True):
                return False, info.get("alerts", [])
        except Exception:
            pass
    return True, []

def export_all_viator_code():
    """Sklada caly kod i konfiguracje projektu VIATOR do pliku viator_caly_projekt.txt (oraz do Pobrane)."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    files = sorted(glob.glob(os.path.join(base_dir, "*.py")) + glob.glob(os.path.join(base_dir, "*.md")) + glob.glob(os.path.join(base_dir, "*.html")))
    parts = ["=== PELNY ZRZUT PROJEKTU VIATOR / AVIATOR ==="]
    for f in files:
        fn = os.path.basename(f)
        if "config" in fn.lower() or "token" in fn.lower():
            continue
        parts.append(f"==> {fn} <==\n" + open(f, encoding="utf-8", errors="ignore").read())
    full_txt = "\n\n".join(parts)
    out1 = os.path.join(base_dir, "viator_caly_projekt.txt")
    open(out1, "w", encoding="utf-8").write(full_txt)
    dl_p = "/storage/emulated/0/Download/viator_caly_projekt.txt"
    try:
        open(dl_p, "w", encoding="utf-8").write(full_txt)
        subprocess.run(["termux-media-scan", dl_p], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass
    print(f"✅ Wyeksportowano cały kod VIATOR ({len(files)} plików) do: {out1} oraz Pobrane/viator_caly_projekt.txt")

if __name__ == "__main__":
    export_all_viator_code()
