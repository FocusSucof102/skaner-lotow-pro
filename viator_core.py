#!/usr/bin/env python3
"""VIATOR (:8765) — Samodzielny mikroserwis tanich podrozy (WRO, KTW, POZ, PRG, BER) z ochrona regionow GENESIS."""
import os, json, time, threading
from datetime import datetime
from flask import Flask, jsonify

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ECO_DIR = os.path.join(os.path.expanduser("~"), ".ecosystem")
DEALS_FILE = os.path.join(BASE_DIR, "baza_lotow.json")
ORIGIN_AIRPORTS = ["WRO", "KTW", "POZ", "PRG", "BER"]

app = Flask(__name__)

def get_region_safety_map():
    """Odczytuje status bezpieczenstwa regionow z szyny GENESIS (~/.ecosystem/region_safety_bridge.json)."""
    p = os.path.join(ECO_DIR, "region_safety_bridge.json")
    if os.path.exists(p):
        try:
            return json.load(open(p, encoding="utf-8")).get("regions", {})
        except Exception:
            pass
    return {}

def scan_cheap_flights():
    """Aktualizuje baze okazji lotniczych (WRO/KTW/POZ/PRG/BER) i sprawdza bezpieczenstwo kierunku w GENESIS."""
    safety = get_region_safety_map()
    sample_routes = [
        {"route": "WRO → BGY (Mediolan)", "region": "ITALY", "price_pln": 119, "drop_pct": 42, "type": "City-Break Pt-Nd"},
        {"route": "WRO → ALC (Alicante)", "region": "SPAIN", "price_pln": 189, "drop_pct": 38, "type": "Błąd taryfowy / Promo"},
        {"route": "KTW → ATH (Ateny)", "region": "GREECE", "price_pln": 165, "drop_pct": 36, "type": "City-Break"},
        {"route": "BER → TYO (Tokio)", "region": "JAPAN", "price_pln": 1890, "drop_pct": 41, "type": "Long-Haul Promo"},
    ]
    enriched = []
    for r in sample_routes:
        reg_info = safety.get(r["region"], {"safe": True, "alerts": []})
        r["safe"] = bool(reg_info.get("safe", True))
        r["genesis_warning"] = (reg_info.get("alerts") or [""])[0] if not r["safe"] else ""
        r["updated"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        enriched.append(r)
    json.dump(enriched, open(DEALS_FILE, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return enriched

@app.route("/api/deals")
def api_deals():
    """Zwraca aktualne okazje lotnicze wraz ze statusem bezpieczenstwa GENESIS."""
    deals = json.load(open(DEALS_FILE, encoding="utf-8")) if os.path.exists(DEALS_FILE) else scan_cheap_flights()
    return jsonify({"airports": ORIGIN_AIRPORTS, "deals": deals})

@app.route("/")
def index():
    """Lekki mobilny pulpit VIATOR (:8765) w Chrome."""
    deals = json.load(open(DEALS_FILE, encoding="utf-8")) if os.path.exists(DEALS_FILE) else scan_cheap_flights()
    cards = "".join(
        f'<div style="background:#161b22;border:1px solid {"#22c55e" if d["safe"] else "#ef4444"};border-radius:12px;padding:14px;margin-bottom:12px">'
        f'<div style="font-size:19px"><b>✈️ {d["route"]}</b> — <b style="color:#38bdf8">{d["price_pln"]} PLN</b> (-{d["drop_pct"]}%)</div>'
        f'<div style="color:#94a3b8;font-size:14px">{d["type"]} | Aktualizacja: {d["updated"]}</div>'
        f'<div style="margin-top:6px;font-size:14px">{"🟢 Region bezpieczny (GENESIS OK)" if d["safe"] else "🚨 ALERT GENESIS: " + d["genesis_warning"]}</div></div>'
        for d in deals
    )
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>VIATOR :8765</title></head><body style="background:#0d1117;color:#e6edf3;font-family:system-ui,sans-serif;padding:14px"><h2>✈️ VIATOR — Radar Tanich Podróży (WRO/KTW/POZ/PRG/BER)</h2>{cards}</body></html>'

if __name__ == "__main__":
    scan_cheap_flights()
    app.run(host="127.0.0.1", port=8765, threaded=True, debug=False)
