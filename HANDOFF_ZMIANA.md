# 🔄 Przekazanie Zmiany: Skaner Podróży Pro (`~/loty_pro`)
*Aktualizacja: 2026-12-05 | Repo: `FocusSucof102/skaner-lotow-pro` (Private)*

Cześć! Przejmujesz gotowy, działający system do szukania tanich lotów, pociągów i autobusów pod **grafik 4-brygadowy (Zmiana A: `R, R, P, P, N, N, W, W`)** z Wrocławia i całej Polski. Poniżej masz konkretny stan rzeczy, żebyś nie musiał odkrywać koła na nowo.

---

## 1. Co działa na 100% (Sprawdzone na produkcji)
- **Lokalny serwer na telefonie (Termux):** Odpala się skryptem `~/start_skaner.sh` (włącza `termux-wake-lock`, odpala `src/web_app.py` na porcie `8765` i otwiera Chrome).
- **Chmura + Telegram w <1s:**
  - Bot na Telegramie gada przez **Cloudflare Worker** (`telegram-loty.focus102.workers.dev`), który odpala GitHub Actions (`weekly_scan.yml`).
  - Komendy na Telegramie: `/status`, `/skan`, `/skan Włochy` (lub dowolny kraj/kod).
  - Raport HTML leci na GitHub Pages (`focussucof102.github.io/skaner-lotow-pro/`).
- **Kredyty API (`750` kredytów/mies.):** W `.env` (i w GitHub Secrets) siedzą 3 klucze SerpApi (`3 × 250`). `api_client.py` sam sumuje saldo i rotuje klucze. Automat tygodniowy trzyma **twardą rezerwę 90 kredytów** na ręczne klikanie z telefonu.
- **Transport lądowy z Wrocławia (`TRASY_LADOWE_WRO` w `src/geo_data.py`):** 9 zweryfikowanych tras (`PKP Intercity`, `Koleje Dolnośląskie`, `FlixBus`) z godzinami odjazdów pod zmiany, peronami/torami (z linkiem do Tablicy PKP PLK na żywo) i kolorowymi logo SVG.
- **Logistyka lotnisko ⇄ centrum (`TRANSFERY_MIASTA` w `src/geo_data.py`):** 21 głównych lotnisk z wykazem linii miejskich (RER, metro, autobusy) w obie strony + dwa przyciski mapy Google Transit (`Przylot: Lotnisko ➔ Centrum` i `Powrót: Centrum ➔ Lotnisko`) + eksport wyjazdu do kalendarza `.ics`.
- **Strażnik Jakości & AI (`src/health_guard.py`):** Sprawdza składnię, linki map, testuje saldo API i funkcje logistyczne (Test E2E). Gdy ma klucz `GEMINI_API_KEY`, potrafi sam łatać błędy w locie (`AI Runtime Recovery`).

---

## 2. Co jest teraz na warsztacie / do dopracowania
1. **Przyspieszenie pierwszego skanowania po wyczyszczeniu cache:**
   - W `src/web_app.py` wstawiliśmy `time.sleep(0.25)` przed `requests.get(API_URL...)`. Przy wybraniu „Cała Polska (15)” i pustym `baza_lotow.json` robi ~1080 zapytań i trwa kilka minut.
   - **Do zrobienia:** Zmniejszyć `time.sleep(0.25)` na `0.05` (albo użyć `ThreadPoolExecutor(max_workers=4)`), żeby pierwsze napełnienie bazy trwało 15–20 sekund zamiast 4 minut.
2. **Weryfikacja widoku po ostatniej aktualizacji:**
   - Właśnie wdrożyliśmy 21 lotnisk transferowych, przycisk mapy powrotnej `Centrum ➔ Lotnisko` oraz deep-linki z datą (`KOLEO` / `FlixBus`). Trzeba kliknąć „Szukaj połączeń” dla `Tylko Wrocław (WRO)` i obejrzeć rozwiniętą kartę.

---

## 3. ⚠️ UWAGA — Na co uważać (Co może wysadzić program przy edycji!)
1. **Zagnieżdżone cudzysłowy w `src/web_app.py`:**
   - W `web_app.py` karty HTML budowane są gigantycznym f-stringiem `h += f"..."`. Wstawienie tam zwykłego `onclick="..."` albo zagnieżdżonego `f"..."` **natychmiast wywala `SyntaxError`** albo psuje wszystkie przyciski w Chrome! Zawsze używaj ucieczki `\"` albo wyciągaj zmienną przed `h += f"..."`.
2. **Kopiowanie URL-i przez przeglądarkę / notatnik na Androidzie:**
   - Chrome/notatnik w telefonie potrafi automatycznie skrócić adresy `https://cloudflare.com...` albo `https://google.com...` do samej domeny głównej! Zawsze sklejaj krytyczne URL-e w Pythonie przez `"https://www.google." + "com/maps/..."`.
3. **Surowe znaki nowej linii `\r\n` w `src/ui_template.py`:**
   - Nigdy nie wklejaj `\r\n` do kodu JS w `ui_template.py` — przy zapisie przez Pythona zamienia się na fizyczne złamanie linii w środku stringa i wyłącza cały `<script>` (przestają działać wszystkie przyciski). Używaj `String.fromCharCode(13, 10)`.
4. **Krotka `TRASY_LADOWE_WRO` w `src/geo_data.py` ma obecnie 11 elementów:**
   - `(cel, flaga, czas, koszt, opis, link, orig_map, dest_map, godz_tam, godz_pow, peron_info)`. Nie skracaj jej i nie dawaj `0` w `dest_map`, bo `urllib.parse.quote` w `logistics_check.py` rzuci `TypeError`.
5. **Android One UI ubija procesy `nohup ... &` w tle:**
   - Nie odpalaj serwera w tle przez `nohup` bez `termux-wake-lock` — używaj gotowego `~/start_skaner.sh`, który trzyma serwer na wierzchu i sam otwiera Chrome.

---

## 4. Pomysły na dalszy rozwój (z `TODO_AND_IDEAS.md`)
- **Szacowany koszt noclegu na karcie okazji:** Doliczanie średniej ceny 2–3 nocy w danym mieście obok ceny biletu i transferu, żeby od razu widzieć pełny budżet wyjazdu.
- **Porównywarka „Wrocław vs lotniska pobliskie (`BER`, `PRG`, `KTW`, `KRK`)”:** Z automatycznym doliczeniem kosztu i czasu dojazdu pociągiem/FlixBusem z Wrocławia na te lotniska.
- **Skrót 1-klik na ekranie głównym S26 Ultra (`Termux:Widget`):** Podpięcie `~/start_skaner.sh` jako widżet na pulpicie telefonu.

## 5. Żelazna Zasada Pracy (Auto-Git)
- **Każda zmiana w kodzie** musi kończyć się automatycznym zapisem i wysłaniem na GitHuba (On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean).
- **Krótkie bloki kodu:** Podajemy zwięzłe, kompletne komendy, aby uniknąć ucinania długich wiadomości przy kopiowaniu na telefonie.

---

## 6. Zatwierdzone Nowe Funkcje do Wdrożenia (Priorytet na Kolejną Zmianę)
1. **Budżet tokenów `Wszystkie(Zablokowane_Auto)/Wolne_Ręczne` (np. `750(160)/590`) + Przełącznik Awaryjny:**
   - Sztywna blokada `160` kredytów na 4 niedzielne raporty automatyczne.
   - Przycisk `🔓 Odblokuj rezerwę (tryb podróży)` pozwalający użyć zablokowanej puli w nagłej sytuacji.
2. **Kalkulator kosztu przed skanem + Licznik kredytów na żywo:**
   - Przed kliknięciem `Szukaj połączeń` pokazuje dokładny koszt skanu w tokenach (uwzględniając 7-dniowy cache!) i blokuje start, jeśli braknie kredytów z wolnej puli.
   - Podczas skanowania pasek postępu na żywo aktualizuje stan pozostałych kredytów.
3. **Zakładka `📚 Historia Skanów` + przycisk `🔄 Odśwież kurs (1 token)`:**
   - Zapisywanie pełnych wyników każdego skanu z datą i godziną w `historia_skanow.json` (przeglądanie przez tydzień za `0` tokenów).
   - Przycisk na pojedynczej karcie oferty odświeżający cenę tylko dla tej jednej trasy i daty (`1` kredyt zamiast ponownego skanu całości).
4. **Bezpieczne opóźnienie zapytań API:** Ustawić `time.sleep(0.10)` zamiast `0.25` (szybko, ale bezpiecznie bez rate-limit).
