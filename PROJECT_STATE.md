# 📋 Stan Projektu: Skaner Podróży Pro
*Ostatnia aktualizacja: 2026-12-04 04:57 CET*

## 1. Architektura i Połączenia w Chmurze
- **Repozytorium GitHub:** `FocusSucof102/skaner-lotow-pro` (gałąź `main`; gotowe do zmiany widoczności na `Private` w *Settings -> Danger Zone* bez utraty działania automatu).
- **Raport online (GitHub Pages):** `https://github.io` (plik `/docs/index.html`).
- **Webhook Telegrama (Cloudflare Worker):** `https://workers.dev` (Account ID: `ea4c5dc9fb2f1b6c7c81e2f4ca9a88ca`). Przechwytuje wiadomości z Telegrama w <1s i uruchamia workflow `weekly_scan.yml` na GitHub Actions (`workflow_dispatch`).
- **Aplikacja lokalna na telefonie (Termux):** `~/loty_pro/src/web_app.py` (adres w Chrome: `http://127.0.0.1:8765`).
- **Plik sekretów lokalnych (chroniony w `.gitignore`):** `~/loty_pro/.env` (`SERPAPI_KEYS`, `GOOGLE_ICAL_URL`, `TELEGRAM_TOKEN`, `TELEGRAM_CHAT_ID`, `GITHUB_PAGES_URL`).

## 2. Zrealizowane i przetestowane funkcjonalności
- **Synchronizacja grafiku 4-brygadowego (Zmiana A):** Cykl 8-dniowy (`R, R, P, P, N, N, W, W`, punkt startowy `2026-04-28`), obsługa backupu **Shifter** (`.json`) oraz prywatnego kalendarza **Google Calendar (`.ics`)**.
- **Ochrona rezerwy tokenów SerpApi + Tryb Awaryjny (`src/auto_weekly_scan.py`):**
  - Automat tygodniowy pilnuje twardej rezerwy **`90` kredytów** na wyszukiwania ręczne z telefonu.
  - Przy wyczerpaniu puli automatu przechodzi w **Tryb Awaryjny**: wysyła połączenia kolejowe i autobusowe z Wrocławia (`0` tokenów) oraz ostatnie loty z `baza_lotow.json` z oznaczeniem archiwalnym.
- **Sterowanie z Telegrama (`src/telegram_bot.py` + Cloudflare Worker):**
  - Komendy `/status`, `/skan` oraz `/skan [kierunek]` działają na żywo przez Webhook Cloudflare i wysyłają raport z nagłówkiem `Cotygodniowy Raport Podróży`.
- **Zweryfikowane trasy kolejowe i autobusowe z Wrocławia (`TRASY_LADOWE_WRO` w `src/geo_data.py`):**
  - 9 połączeń przypisanych wyłącznie do przewoźników fizycznie kursujących z Wrocławia (`PKP Intercity`, `Koleje Dolnośląskie`, `FlixBus` — usunięto błędny RegioJet na trasie Wrocław–Wiedeń).
  - Kolorowe logo SVG przewoźników (`logo_przewoznika()` w `src/geo_data.py`: `FLIXBUS 🚌`, `KD 🚆`, `PKP 🚆`, `ČD 🚆`, `RJ 🚌`, `FR ✈️`, `W6 ✈️`, `LO ✈️`, `LH ✈️`).
- **Audyt logistyczny (`src/logistics_check.py`) i Asystent Trasy / Tłumacz (`src/assistant_data.py`):**
  - Święta państwowe (Nager.Date), bufor odpoczynku po zmianie nocnej (`N`), czas powrotu przed zmianą ranną (`R`), koszty transferów z lotnisk, linki do nawigacji Google Maps oraz dwustronny tłumacz głosowy ze słownikiem offline.

## 3. Punkt wznowienia (Następne kroki po otwarciu nowego okna)
1. **Uruchomienie i weryfikacja lokalnego serwera (`python ~/loty_pro/src/web_app.py`):**
   - Naprawiono błąd `TypeError: quote_from_bytes() expected bytes` (wstawiono nazwy docelowych stacji/miast w `TRASY_LADOWE_WRO` oraz zabezpieczono `urllib.parse.quote` w `src/logistics_check.py`).
   - Po uruchomieniu `python ~/loty_pro/src/web_app.py` otwieramy `http://127.0.0.1:8765` w Chrome, klikamy **Szukaj połączeń** i sprawdzamy: dojście paska postępu do `100%`, podział tras na `3–4 dni`, `City Break` i `Dni Robocze`, przełączanie zakładek oraz przycisk `Rozwiń ▼`.
2. **Dodanie nowego klucza SerpApi (250 kredytów):**
   - Wpisanie klucza do sekretu `SERPAPI_KEYS` na GitHubie (*Settings -> Secrets and variables -> Actions*) oraz do pliku `~/loty_pro/.env`, aby aktywować pobieranie połączeń lotniczych.
3. **Przełączenie repozytorium na `Private` (opcjonalnie):**
   - W ustawieniach GitHub (*Settings -> Danger Zone -> Change repository visibility -> Make private*).
4. **Kolejne rozszerzenia z `TODO_AND_IDEAS.md`:**
   - Tryb wakacyjny (wyszukiwanie 7–14 dni dla dłuższych urlopów z Kalendarza Google) oraz eksport wybranej oferty do pliku kalendarza `.ics`.
