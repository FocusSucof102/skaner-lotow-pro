# 🛡️ Raport Strażnika Jakości & AI (`health_guard.py`)
- **Data audytu:** 2026-12-06 08:07:41
- **Nadzór AI (Gemini):** ⚪ Tryb lokalny
- **Status ogólny:** 🔴 WYMAGA UWAGI

## Wykonane naprawy automatyczne:
- Brak usterek do naprawy.

## Wyniki weryfikacji modułów:
- ✅ logistics_check.py: link Nawigacji GPS & Trasy poprawny.
- ✅ Wszystkie przyciski JS (startSkan, filtrujSekcje, toggleDet, pobierzICS) zweryfikowane.
- ✅ __init__.py: składnia Python OK.
- ✅ api_client.py: składnia Python OK.
- ✅ auto_weekly_scan.py: składnia Python OK.
- ✅ calendar_sync.py: składnia Python OK.
- ✅ config.py: składnia Python OK.
- ✅ geo_data.py: składnia Python OK.
- ✅ health_guard.py: składnia Python OK.
- ✅ logistics_check.py: składnia Python OK.
- ✅ offline_translator.py: składnia Python OK.
- ✅ telegram_bot.py: składnia Python OK.
- ✅ telegram_commands.py: składnia Python OK.
- ✅ tg_commands.py: składnia Python OK.
- ✅ travel_assistant.py: składnia Python OK.
- ✅ ui_template.py: składnia Python OK.
- ✅ Test E2E Logistyka: funkcje obliczeń czasu i audytu zweryfikowane.
- ❌ web_app.py: błąd składni ->   File "/home/runner/work/skaner-lotow-pro/skaner-lotow-pro/src/web_app.py", line 225
    ']}', '{o['wylot']}', '{o['powrot']}', '{o['linia']} | Koszt: {o['razem']} zl')\">📅 .ics</button></div></div><div id='det_{uid}' class='det-box' style='display:none'><div id='godz_{uid}'><b>{logo_przewoznika(o['linia'], o['cel'])} TAM:</b> {gt_txt} &nbsp;|&nbsp; <b>POWRÓT:</b> {gp_txt} {btn_g}</div>{sprawdz_kolizje_terminu(o['wylot'], o['powrot'], mapa_kal)}{peron_html}{nocl_html}<div style='margin-top:6px'><b>💰 Koszt:</b> Bilet {o['cena']} zł + Transfer {o['t_koszt']} zł {f'+ Dojazd WRO {o["doj_k"]} zł' if o['start']!='WRO' else ''} = <b>{o['razem']} zł</b></div><div style='margin-top:6px'><b>🚌 Dojazd ({o['km']} km, ~{o['t_min']} min):</b><ul style='margin:4px 0 0 18px;padding:0'>{doj_h}{tr_h}</ul></div><div style='margin-top:6px'><b>🚦 Audyt utrudnień:</b> <a href='{o['lk_utr']}' target='_blank' rel='noopener noreferrer' style='color:#58a6ff'>🚌 Przylot: Lotnisko ➔ Centrum ↗</a>{str_link}{ics_btn}</div></div></div>"
                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     ^
SyntaxError: f-string: unterminated string

- ❌ Test E2E API: 0 dostępnych kredytów SerpApi.
