
## 3. Tryb awaryjny automatu tygodniowego (przy braku tokenów API)
- **Zawsze aktywne trasy lądowe:** Automat generuje i wysyła na Telegrama połączenia Pociąg/Autobus z Wrocławia (0 tokenów).
- **Fallback na dane z Cache (`baza_lotow.json`):** Gdy pula automatu spadnie do 0 (rezerwa 90 kredytów), skrypt ładuje ostatnie zapisane loty dla nadchodzących przerw wolnych i oznacza je adnotacją: `⚠️ Dane archiwalne z dnia [DATA] — sprawdź aktualną cenę u przewoźnika`.

## 4. Walidacja tras lądowych
- Każde połączenie Pociąg/Autobus musi być przypisane wyłącznie do przewoźnika faktycznie obsługującego dane miasto wyjazdu (np. z Wrocławia: PKP Intercity, Koleje Dolnośląskie, FlixBus — bez RegioJet).

---
### 📌 Zapisane do zrobienia (2026-12-14 19:50)
1. **Usunięcie dublowania kart lądowych (`web_app.py`):** Scalenie powtarzających się kart autobusów/pociągów na te same daty (np. Praga z `DLUGIE` i `CB` oraz identycznych okien bez rozkładu LIVE) w jedną przejrzystą kartę z wyborem wariantów godzin.
2. **Wyświetlanie wielu godzin w ciągu dnia (`live_ground.py`):** Pokazywanie kilku konkretnych godzin odjazdu (rano / południe / wieczór) z `last_ground_raw.json` zamiast jednego sztywnego okna `06:30`.
3. **Przeniesienie klucza `SERPAPI_KEYS` z `config.py` wyłącznie do pliku `.env`** i odświeżenie klucza.
