"""
Moduł: config.py
Opis: Centralna konfiguracja aplikacji. Przechowuje klucze API, podział miesięcznego limitu
      tokenów SerpApi (250/mies. -> 160 automat tygodniowy + 90 rezerwa ręczna),
      słowa kluczowe blokujące dni w kalendarzu oraz bazę kierunków obsługiwanych z lotnisk.
"""
import os

# Klucz SerpApi pobierany ze zmiennej środowiskowej (GitHub Secrets) lub lokalny
API_KEYS = [k.strip() for k in (os.environ.get("SERPAPI_KEYS") or "").split(",") if k.strip()]
API_KEY = API_KEYS[0] if API_KEYS else ""
API_URL = "https://serpapi.com" + "/search.json"
ACCOUNT_URL = "https://serpapi.com" + "/account.json"

# Tajny link iCal (.ics) z Kalendarza Google (pobierany ze zmiennej lub pliku lokalnego)
ICAL_URL = os.environ.get("GOOGLE_ICAL_URL") or ""

# Budżet miesięczny SerpApi (250 zapytań w darmowym planie)
LIMIT_MIESIECZNY = 250
PULA_AUTOMAT_TYGODNIOWY = 160   # 40 zapytań na tydzień dla GitHub Actions
REZERWA_RECZNA_MIN = 90         # Twardy próg bezpieczeństwa - automat nie ruszy tej puli

# Ścieżki plików roboczych
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_FILE = os.path.join(BASE_DIR, "baza_lotow.json")
HTML_OUTPUT = os.path.join(BASE_DIR, "docs", "index.html")
LOCAL_CALENDAR = os.path.expanduser("~/storage/downloads/moje_dni.json")

# Słowa kluczowe, które automatycznie blokują dzień jako pracujący/niedostępny
SLOWA_BLOKUJACE = [
    "praca", "dniówka", "dniowka", "nocka", "zmiana", "zm ",
    "dyżur", "dyzur", "lekarz", "wesele", "ważne", "wazne", "blokuj"
]

# Najpopularniejsze bezpośrednie kierunki z głównych lotnisk (do dynamicznej podpowiedzi w UI)
KIERUNKI_Z_LOTNISKA = {
    "WRO": ["Hiszpania", "Włochy", "Wielka Brytania", "Malta", "Portugalia", "Grecja", "Norwegia", "Francja", "Holandia", "Irlandia", "ALC Alicante", "AGP Malaga", "BCN Barcelona", "BGY Mediolan", "CIA Rzym", "STN Londyn", "MLA Malta", "LIS Lizbona", "OSL Oslo", "EIN Eindhoven"],
    "KTW": ["Hiszpania", "Włochy", "Grecja", "Cypr", "Wielka Brytania", "Niemcy", "Norwegia", "ALC Alicante", "CTA Katania", "ATH Ateny", "LCA Larnaka", "LTN Londyn", "DTM Dortmund"],
    "POZ": ["Hiszpania", "Włochy", "Wielka Brytania", "Grecja", "Irlandia", "Dania", "ALC Alicante", "BGY Mediolan", "STN Londyn", "DUB Dublin", "CPH Kopenhaga"],
    "KRK": ["Hiszpania", "Włochy", "Francja", "Wielka Brytania", "Grecja", "Portugalia", "Norwegia", "BCN Barcelona", "CIA Rzym", "BVA Paryż", "STN Londyn", "ATH Ateny", "LIS Lizbona"],
    "BER": ["Hiszpania", "Włochy", "Portugalia", "Grecja", "Francja", "Islandia", "Turcja", "PMI Majorka", "TFS Teneryfa", "LIS Lizbona", "ATH Ateny", "KEF Islandia", "NCE Nicea"],
    "PRG": ["Hiszpania", "Włochy", "Francja", "Wielka Brytania", "Portugalia", "Holandia", "BCN Barcelona", "FCO Rzym", "ORY Paryż", "AMS Amsterdam", "LIS Lizbona"]
}


def zaladuj_klucze_serpapi():
    """Dokumentacja funkcji zaladuj_klucze_serpapi."""
    env_path = "/data/data/com.termux/files/home/loty_pro/.env"
    raw = os.environ.get("SERPAPI_KEYS") or os.environ.get("SERPAPI_KEY") or ""
    if os.path.exists(env_path):
        for ln in open(env_path, encoding="utf-8"):
            if ln.startswith("SERPAPI_KEYS=") or ln.startswith("SERPAPI_KEY="):
                val = ln.split("=", 1)[1].strip().strip('"').strip("'")
                if val:
                    raw = val
                    break
    return [k.strip() for k in raw.split(",") if k.strip()]

SERPAPI_KEYS = zaladuj_klucze_serpapi()
