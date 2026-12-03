# Instrukcja Architektoniczna Projektu (AI Context)

## Cel systemu
Skaner połączeń lotniczych, kolejowych i autobusowych dopasowany do 8-dniowego cyklu pracy czterobrygadowej (Zmiana A: R, R, N, N, 4 dni wolnego), z kotwicą cyklu: `2027-01-02 = Dzień 1 (R)`.

## Zasady biznesowe (krytyczne)
1. **Bufor po nocce (Dzień 1 wolnego):** Użytkownik schodzi ze zmiany nocnej rano Dnia 1. Wylot możliwy dopiero od godz. `16:00` (wyjazd wielodniowy) lub `17:00` (City Break bez noclegu z powrotem rano Dnia 2).
2. **Bufor przed ranną zmianą (Dzień 4 wolnego):** Dnia 5 o 06:00 zaczyna się zmiana ranna. Powrót na lotnisko docelowe musi nastąpić najpóźniej do `18:00` Dnia 4 (z uwzględnieniem czasu powrotu z obcego lotniska do Wrocławia).
3. **Budżet tokenów SerpApi (250/mies.):** 160 zapytań/mies. zarezerwowane dla automatycznego harmonogramu GitHub Actions, 90 zapytań/mies. dla ręcznych wyszukiwań użytkownika. Nigdy nie przekraczać rezerwy w trybie automatycznym.
4. **Sortowanie wyników:** Wrocław (`WRO`) zawsze na górze każdej grupy cenowej, pozostałe lotniska rosnąco według dystansu od Wrocławia, następnie po łącznym koszcie (`Bilet + Transfer na miejscu + Dojazd z/do WRO`).

## Struktura modułów w `src/`
- `config.py`: Stałe, klucze API (env + fallback), limity puli tokenów, mapy kierunków z lotnisk.
- `geo_data.py`: Wbudowane herby miast (SVG), flagi państw, koszty/czasy dojazdu z WRO na inne lotniska, bazy transferów lotnisko-centrum z linkami do rozkładów jazdy.
- `calendar_sync.py`: Generator cyklu Zmiany A (18 miesięcy naprzód), parser backupu aplikacji Shifter (`shifter-backup-*.json`), parser Kalendarza Google (`.ics`) z automatycznym blokowaniem po słowach kluczowych.
- `api_client.py`: Komunikacja z SerpApi (`google_travel_explore` + `google_flights`), sprawdzanie salda konta (`0` kredytów) oraz 7-dniowy cache w `baza_lotow.json`.
- `web_app.py`: Serwer HTTP (`ThreadingHTTPServer`) i nowoczesny interfejs webowy (Glassmorphism UI, pasek postępu, rozwijane karty szczegółów).
