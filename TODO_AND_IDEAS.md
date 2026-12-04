
## 3. Tryb awaryjny automatu tygodniowego (przy braku tokenów API)
- **Zawsze aktywne trasy lądowe:** Automat generuje i wysyła na Telegrama połączenia Pociąg/Autobus z Wrocławia (0 tokenów).
- **Fallback na dane z Cache (`baza_lotow.json`):** Gdy pula automatu spadnie do 0 (rezerwa 90 kredytów), skrypt ładuje ostatnie zapisane loty dla nadchodzących przerw wolnych i oznacza je adnotacją: `⚠️ Dane archiwalne z dnia [DATA] — sprawdź aktualną cenę u przewoźnika`.

## 4. Walidacja tras lądowych
- Każde połączenie Pociąg/Autobus musi być przypisane wyłącznie do przewoźnika faktycznie obsługującego dane miasto wyjazdu (np. z Wrocławia: PKP Intercity, Koleje Dolnośląskie, FlixBus — bez RegioJet).
