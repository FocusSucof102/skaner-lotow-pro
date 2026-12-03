# Historia Zmian (Changelog)

## - 2026-12-03
### Dodano
- Modułową architekturę w katalogu `src/` oraz dokumentację `AI_CONTEXT.md` pod rozwój przez inne modele AI.
- Licznik pozostałych kredytów SerpApi na żywo z podziałem na pulę automatyczną (160) i ręczną (90).
- Wbudowane wektorowe herby miast (SVG) eliminujące błędy ładowania obrazków z zewnętrznych serwerów.
- Wizualny pasek postępu skanowania (0-100%), wybór miesięcy za pomocą kafelków oraz podpowiedzi kierunków dla wybranych lotnisk.
- Pełne uwzględnienie czasu powrotu z lotnisk alternatywnych (BER, PRG, KTW, POZ, KRK, VIE) do Wrocławia w kalkulacji czasu netto.

### Naprawiono
- Błąd automatycznego zwijania się rozwiniętych kart szczegółów podczas odświeżania statusu w JS.
- Błąd otwierania linków zewnętrznych (`about:blank#blocked`) poprzez poprawne formatowanie adresów HTTPS i `rel="noopener noreferrer"`.

## - 2026-12-03
### Dodano
- Pierwszą wersję skanera opartą o SerpApi, grafik Zmiany A, backup Shiftera oraz kalendarz `.ics`.
