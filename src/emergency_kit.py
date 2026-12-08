import requests

KURS_OFFLINE = {"EUR": 4.30, "GBP": 5.45, "CZK": 0.172, "HUF": 0.0108, "NOK": 0.38, "SEK": 0.39, "DKK": 0.58, "CHF": 4.85}

INFO_KRAJE = {
    "ES": ("🇪🇸 Hiszpania", "112 • Konsulat RP Madryt/Barcelona: +34 913 736 605", "💳 Wszędzie karta/telefon (EUR). W autobusach miejskich (np. Alicante/Malaga) płacisz kartą zbliżeniowo u kierowcy."),
    "IT": ("🇮🇹 Włochy", "112 • Konsulat RP Rzym/Mediolan: +39 06 362 04 300", "💳 Kartą zbliżeniową odbijesz przejazd bezpośrednio przy kasowniku w metrze i autobusie (system Tap&Go)."),
    "GB": ("🇬🇧 Wielka Brytania", "999 / 112 • Konsulat RP Londyn/Manchester: +44 20 7822 8900", "💳 Gotówka zbędna (GBP). W londyńskim metrze i autobusach odbijasz zwykłą kartę bankową zamiast kupować bilet."),
    "CZ": ("🇨🇿 Czechy", "112 / 155 • Ambasada RP Praga: +420 220 400 111", "💳 Wszędzie zapłacisz kartą (CZK). W praskich tramwajach i metrze są żółte automaty zbliżeniowe wewnątrz pojazdu."),
    "DE": ("🇩🇪 Niemcy", "112 / 110 • Ambasada RP Berlin: +49 30 223 13 0", "💳 W mniejszych piekarniach i budkach z jedzeniem warto mieć 10–20 EUR w gotówce; bilety kolejowe kupisz w aplikacji DB."),
    "AT": ("🇦🇹 Austria", "112 / 144 • Ambasada RP Wiedeń: +43 1 870 15 100", "💳 Wszędzie karta (EUR). Bilety na metro i tramwaje w Wiedniu kupisz w automatach na stacji lub w aplikacji WienMobil."),
    "HU": ("🇭🇺 Węgry", "112 • Ambasada RP Budapeszt: +36 1 413 8200", "💳 Karta działa wszędzie (HUF) — nie wymieniaj forintów w kantorze na lotnisku. Bilety ZTM kupisz w aplikacji BudapestGO."),
    "GR": ("🇬🇷 Grecja", "112 • Ambasada RP Ateny: +30 210 679 7700", "💳 Karta działa w większości miejsc (EUR), miej 10–15 EUR drobnych na mniejsze tawerny lub bilety autobusowe."),
    "MT": ("🇲🇹 Malta", "112 • Ambasada RP Valletta: +356 2124 4306", "💳 W autobusach na Malcie płacisz kartą zbliżeniową bezpośrednio przy wejściu u kierowcy (EUR)."),
    "NO": ("🇳🇴 Norwegia", "112 / 113 • Ambasada RP Oslo: +47 24 11 08 50", "💳 Kraj bezgotówkowy (NOK) — 100% płatności kartą/Apple Pay/Google Pay, bilety w aplikacji Ruter / Vy.")
}

def pobierz_kursy_nbp():
    kursy = dict(KURS_OFFLINE)
    try:
        r = requests.get("https://api.nbp." + "pl/api/exchangerates/tables/A/?format=json", timeout=4).json()
        for item in r[0].get("rates", []):
            c = item.get("code")
            if c in kursy:
                kursy[c] = round(float(item["mid"]), 4)
    except Exception:
        pass
    return kursy

def generuj_info_ratunkowe_kraju(kod_lub_cel):
    k = str(kod_lub_cel or "").upper()
    mapa = {"ALC":"ES","AGP":"ES","BCN":"ES","MAD":"ES","PMI":"ES","TFS":"ES","BGY":"IT","CIA":"IT","FCO":"IT","NAP":"IT","CTA":"IT","BRI":"IT","STN":"GB","LTN":"GB","LGW":"GB","LHR":"GB","MAN":"GB","PRG":"CZ","PRAG":"CZ","BER":"DE","DRS":"DE","DREZN":"DE","BERLIN":"DE","VIE":"AT","WIED":"AT","BUD":"HU","BUDAP":"HU","ATH":"GR","MLA":"MT","OSL":"NO","TRF":"NO"}
    kr = next((v for key, v in mapa.items() if key in k), "")
    if kr not in INFO_KRAJE:
        return "<div style='margin-top:6px;font-size:0.75rem;color:#8b949e'>🆘 <b>Numer alarmowy UE:</b> 112 • Płatności kartą wielowalutową (Revolut/Zen/bank) bez przewalutowania.</div>"
    naz, tel, plat = INFO_KRAJE[kr]
    return f"<div style='margin-top:6px;padding:6px;background:rgba(218,54,51,0.1);border:1px solid #da363344;border-radius:6px;font-size:0.75rem'><div>🆘 <b>Alarm & Konsulat RP ({naz}):</b> {tel}</div><div style='margin-top:3px'>{plat}</div></div>"

def generuj_tryb_awaryjny_i_waluty_html():
    k = pobierz_kursy_nbp()
    opts = "".join([f"<option value='{v}'>{c} (1 {c} = {v} zł)</option>" for c, v in k.items()])
    return f"""<div style='background:#161b22;border:1px solid #30363d;border-radius:10px;padding:10px;margin-bottom:10px'>
      <div style='font-size:0.8rem;color:#ffd166;font-weight:bold;margin-bottom:6px'>💱 Przelicznik Walut NBP (Live + Offline):</div>
      <div style='display:flex;gap:6px;align-items:center;flex-wrap:wrap'>
        <input id='walKwota' type='number' value='10' oninput='przeliczWalute()' style='width:85px'>
        <select id='walKurs' onchange='przeliczWalute()' style='width:auto'>{opts}</select>
        <span style='font-size:0.9rem'>= <b id='walWynik' style='color:#74c69d'>{round(10*k['EUR'],2)} zł</b></span>
      </div>
      <div style='margin-top:10px;padding-top:8px;border-top:1px dashed #30363d'>
        <div style='font-size:0.8rem;color:#ff7b72;font-weight:bold;margin-bottom:4px'>🆘 Tryb Awaryjny (Opóźniony lot / Powrót do WRO):</div>
        <div style='font-size:0.74rem;color:#c9d1d9;margin-bottom:6px'>• Opóźnienie &gt;3h lub odwołanie lotu UE: przysługuje <b>250 €</b> (&lt;1500 km), <b>400 €</b> (1500–3500 km) lub <b>600 €</b> (&gt;3500 km) + darmowy hotel i posiłki od linii.</div>
        <div style='display:flex;gap:6px;flex-wrap:wrap'>
          <a href='https://google.com' target='_blank' class='btn' style='background:#da3633'>✈️ Najbliższy lot do WRO ↗</a>
          <a href='https://koleo.pl' target='_blank' class='btn' style='background:#1f6feb'>🚆 Pociąg powrotny (Koleo) ↗</a>
          <a href='https://flixbus.pl' target='_blank' class='btn' style='background:#238636'>🚌 FlixBus do Wrocławia ↗</a>
        </div>
      </div>
    </div>"""
