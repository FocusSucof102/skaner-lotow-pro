from travel_safety_data import INFO_KRAJE, MAPA_KODOW_KRAJOW, pobierz_komunikaty_msz_live, pobierz_kursy_nbp

def _formatuj_telefon(tel):
    """Dokumentacja funkcji _formatuj_telefon."""
    for pref in ("+356", "+420", "+351", "+34", "+39", "+44", "+49", "+43", "+36", "+30", "+47", "+33"):
        if tel.startswith(pref):
            return pref + " " + tel[len(pref):]
    return tel

def generuj_info_ratunkowe_kraju(kod_lub_cel):
    """Dokumentacja funkcji generuj_info_ratunkowe_kraju."""
    k = str(kod_lub_cel or "").upper()
    kr = next((v for key, v in MAPA_KODOW_KRAJOW.items() if key in k), "")
    odyseusz_url = "https://odyseusz.msz." + "gov.pl/"
    iso3_map = {"ES":"ESP","IT":"ITA","CZ":"CZE","DE":"DEU","AT":"AUT","HU":"HUN","GR":"GRC","MT":"MLT","NO":"NOR","PT":"PRT","FR":"FRA"}
    reopen_url = ("https://reopen.europa." + f"eu/pl/from-to/PL/{iso3_map[kr]}") if kr in iso3_map else ("https://reopen.europa." + "eu/pl")

    if kr not in INFO_KRAJE:
        return (
            "<div style='margin-top:6px;padding:7px;background:rgba(218,54,51,0.1);border:1px solid #da363344;border-radius:6px;font-size:0.75rem'>"
            "<div>🆘 <b>Telefon alarmowy UE:</b> <a href='tel:112' style='background:#da3633;color:#fff;padding:2px 7px;border-radius:5px;text-decoration:none;font-weight:bold'>📞 Zadzwoń 112</a> • Płatności kartą wielowalutową bez przewalutowania.</div>"
            f"<div style='margin-top:4px'>🇵🇱 <b>Systemy RP:</b> Dowód osobisty/paszport + EKUZ • <a href='{odyseusz_url}' target='_blank' rel='noopener noreferrer' style='color:#58a6ff'>Rejestracja Odyseusz ↗</a> | 🌍 <b>UE:</b> <a href='{reopen_url}' target='_blank' rel='noopener noreferrer' style='color:#74c69d'>Re-open EU ↗</a></div>"
            "</div>"
        )

    naz, tel_alarm, placowka, tel_konsul, msz_slug, dok_pl, sys_cel_naz, sys_cel_url, dok_cel, roznice, plat = INFO_KRAJE[kr]
    msz_url = "https://www.gov." + f"pl/web/dyplomacja/{msz_slug}"
    tel_konsul_disp = _formatuj_telefon(tel_konsul)

    kraj_slowo = naz.split(" ", 1)[-1].lower()[:5]
    live_alert_html = ""
    for tyt, lk in pobierz_komunikaty_msz_live():
        if kraj_slowo in tyt.lower():
            live_alert_html = f"<div style='margin-top:4px;padding:4px 6px;background:#da363322;border-left:3px solid #da3633;color:#ff7b72'>🚨 <b>Komunikat MSZ RP (LIVE):</b> <a href='{lk or msz_url}' target='_blank' rel='noopener noreferrer' style='color:#ffd166'>{tyt} ↗</a></div>"
            break

    return f"""<div style='margin-top:6px;padding:8px;background:rgba(218,54,51,0.09);border:1px solid #da363355;border-radius:8px;font-size:0.75rem;line-height:1.45'>
      <div style='display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-bottom:5px'>
        <b>🆘 Telefony ({naz}):</b>
        <a href='tel:{tel_alarm}' style='background:#da3633;color:#fff;padding:3px 8px;border-radius:6px;text-decoration:none;font-weight:bold'>📞 Alarm {tel_alarm}</a>
        <a href='tel:{tel_konsul}' style='background:#1f6feb;color:#fff;padding:3px 8px;border-radius:6px;text-decoration:none;font-weight:bold'>📞 {placowka}: {tel_konsul_disp}</a>
      </div>
      <div style='margin-top:4px;padding:5px 7px;background:#0d1117;border-radius:6px;border-left:3px solid #58a6ff'>
        <div>🇵🇱 <b>Źródło 1 — Systemy Państwowe RP (MSZ / Odyseusz):</b> {dok_pl}</div>
        <div style='margin-top:2px'><a href='{msz_url}' target='_blank' rel='noopener noreferrer' style='color:#58a6ff'>MSZ RP: {naz} ↗</a> &nbsp;|&nbsp; <a href='{odyseusz_url}' target='_blank' rel='noopener noreferrer' style='color:#ffd166'>Zgłoś podróż w Odyseuszu ↗</a></div>
      </div>
      <div style='margin-top:4px;padding:5px 7px;background:#0d1117;border-radius:6px;border-left:3px solid #74c69d'>
        <div>🌍 <b>Źródło 2 — System Państwa Docelowego ({sys_cel_naz}):</b> {dok_cel}</div>
        <div style='margin-top:2px'><a href='{sys_cel_url}' target='_blank' rel='noopener noreferrer' style='color:#74c69d'>Serwis rządowy {naz} ↗</a> &nbsp;|&nbsp; <a href='{reopen_url}' target='_blank' rel='noopener noreferrer' style='color:#58a6ff'>Wymogi wjazdu UE: {naz} ↗</a></div>
      </div>
      <div style='margin-top:4px;padding:4px 7px;background:rgba(255,209,102,0.12);border-radius:6px;color:#ffd166'>
        ⚖️ <b>Porównanie źródeł i różnice:</b> {roznice}
      </div>
      {live_alert_html}
      <div style='margin-top:5px'>{plat}</div>
    </div>"""

def generuj_tryb_awaryjny_i_waluty_html():
    """Dokumentacja funkcji generuj_tryb_awaryjny_i_waluty_html."""
    k = pobierz_kursy_nbp()
    opts = "".join([f"<option value='{v}'>{c} (1 {c} = {v} zł)</option>" for c, v in k.items()])
    odyseusz_url = "https://odyseusz.msz." + "gov.pl/"
    msz_all_url = "https://www.gov." + "pl/web/dyplomacja/informacje-dla-podrozujacych"
    return f"""<div style='background:#161b22;border:1px solid #30363d;border-radius:10px;padding:10px;margin-bottom:10px'>
      <div style='font-size:0.8rem;color:#ffd166;font-weight:bold;margin-bottom:6px'>💱 Przelicznik Walut NBP (Live + Offline):</div>
      <div style='display:flex;gap:6px;align-items:center;flex-wrap:wrap'>
        <input id='walKwota' type='number' value='10' oninput='przeliczWalute()' style='width:85px'>
        <select id='walKurs' onchange='przeliczWalute()' style='width:auto'>{opts}</select>
        <span style='font-size:0.9rem'>= <b id='walWynik' style='color:#74c69d'>{round(10*k['EUR'],2)} zł</b></span>
      </div>
      <div style='margin-top:10px;padding-top:8px;border-top:1px dashed #30363d'>
        <div style='font-size:0.8rem;color:#ff7b72;font-weight:bold;margin-bottom:4px'>🆘 Tryb Awaryjny, Szybkie Połączenie i Rejestracja MSZ:</div>
        <div style='font-size:0.74rem;color:#c9d1d9;margin-bottom:6px'>• Opóźnienie &gt;3h lub odwołanie lotu UE: przysługuje <b>250 €</b> (&lt;1500 km), <b>400 €</b> (1500–3500 km) lub <b>600 €</b> (&gt;3500 km) + darmowy hotel i posiłki od linii.</div>
        <div style='display:flex;gap:6px;flex-wrap:wrap'>
          <a href='tel:112' class='btn' style='background:#da3633'>📞 Alarm UE: 112</a>
          <a href='tel:+48225238880' class='btn' style='background:#1f6feb'>📞 Dyżurny MSZ RP (+48 22 523 8880)</a>
          <a href='{odyseusz_url}' target='_blank' rel='noopener noreferrer' class='btn' style='background:#d97706'>🇵🇱 System Odyseusz ↗</a>
          <a href='{msz_all_url}' target='_blank' rel='noopener noreferrer' class='btn' style='background:#30363d'>📋 Ostrzeżenia MSZ RP ↗</a>
          <a href='https://koleo.pl' target='_blank' rel='noopener noreferrer' class='btn' style='background:#1f6feb'>🚆 Pociąg powrotny ↗</a>
          <a href='https://flixbus.pl' target='_blank' rel='noopener noreferrer' class='btn' style='background:#238636'>🚌 FlixBus do WRO ↗</a>
        </div>
      </div>
    </div>"""
