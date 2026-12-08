import xml.etree.ElementTree as ET
import requests

KURS_OFFLINE = {"EUR": 4.30, "GBP": 5.45, "CZK": 0.172, "HUF": 0.0108, "NOK": 0.38, "SEK": 0.39, "DKK": 0.58, "CHF": 4.85}

MAPA_KODOW_KRAJOW = {
    "ALC":"ES","AGP":"ES","BCN":"ES","MAD":"ES","PMI":"ES","TFS":"ES","HISZPAN":"ES",
    "BGY":"IT","CIA":"IT","FCO":"IT","NAP":"IT","CTA":"IT","BRI":"IT","WŁOCH":"IT","WLOCH":"IT",
    "STN":"GB","LTN":"GB","LGW":"GB","LHR":"GB","MAN":"GB","BRYTAN":"GB","LONDYN":"GB",
    "PRG":"CZ","PRAG":"CZ","CZECH":"CZ",
    "BER":"DE","DRS":"DE","DREZN":"DE","BERLIN":"DE","NIEMC":"DE",
    "VIE":"AT","WIED":"AT","AUSTRI":"AT",
    "BUD":"HU","BUDAP":"HU","WĘGR":"HU","WEGR":"HU",
    "ATH":"GR","GRECJ":"GR",
    "MLA":"MT","MALT":"MT",
    "OSL":"NO","TRF":"NO","NORWEG":"NO",
    "LIS":"PT","OPO":"PT","PORTUGAL":"PT",
    "BVA":"FR","ORY":"FR","CDG":"FR","NCE":"FR","FRANCJ":"FR","PARY":"FR"
}

INFO_KRAJE = {
    "ES": (
        "🇪🇸 Hiszpania", "112", "Konsulat RP Madryt/Barcelona", "+34913736605",
        "hiszpania", "Dowód osobisty lub paszport (ważny w dniu wjazdu) + karta EKUZ. Zalecana rejestracja w systemie Odyseusz.",
        "Ministerio del Interior / Protección Civil (ES)", "https://interior.gob.es", "Dowód osobisty UE lub paszport; w regionach turystycznych obowiązek meldunkowy w hotelu (skan/dane dokumentu).",
        "Brak rozbieżności w dokumentach wjazdu (Strefa Schengen). Lokalnie w Hiszpanii obowiązują podwyższone alerty antyterrorystyczne (poziom 4/5) w centrach miast i na lotniskach.",
        "💳 Wszędzie karta/telefon (EUR). W autobusach miejskich (np. Alicante/Malaga) płacisz kartą zbliżeniowo u kierowcy."
    ),
    "IT": (
        "🇮🇹 Włochy", "112", "Konsulat RP Rzym/Mediolan", "+390636204300",
        "wlochy", "Dowód osobisty lub paszport + karta EKUZ. MSZ zaleca ubezpieczenie kosztów leczenia (EKUZ nie pokrywa transportu medycznego do PL).",
        "Viaggiare Sicuri / Ministero degli Esteri (IT)", "https://viaggiaresicuri.it", "Dowód osobisty UE lub paszport; obowiązkowy podatek turystyczny (tassa di soggiorno) płatny w obiekcie noclegowym.",
        "MSZ RP podkreśla konieczność dodatkowego ubezpieczenia ponad EKUZ; system włoski dodatkowo wskazuje na lokalne alerty sejsmiczne/wulkaniczne (Etna/Kampania) i strefy ZTL.",
        "💳 Kartą zbliżeniową odbijesz przejazd bezpośrednio przy kasowniku w metrze i autobusie (system Tap&Go)."
    ),
    "GB": (
        "🇬🇧 Wielka Brytania", "999", "Konsulat RP Londyn/Manchester", "+442078228900",
        "wielkabrytania", "WYMAGANY PASZPORT (polski dowód osobisty NIE uprawnia do wjazdu!) + elektroniczna autoryzacja podróży UK ETA. Karta EKUZ działa tylko w nagłych wypadkach w NHS.",
        "GOV.UK Foreign Travel & Border Force (UK)", "https://www.gov.uk", "Obowiązkowy paszport ważny przez cały okres pobytu + zatwierdzony cyfrowy wniosek ETA powiązkany z paszportem.",
        "⚠️ ISTOTNA RÓŻNICA POZA UE/SCHENGEN: Brak możliwości wjazdu na polski dowód osobisty (wymagany paszport + płatne UK ETA); pełna rekomendacja prywatnej polisy KL.",
        "💳 Gotówka zbędna (GBP). W londyńskim metrze i autobusach odbijasz zwykłą kartę bankową zamiast kupować bilet."
    ),
    "CZ": (
        "🇨🇿 Czechy", "112", "Ambasada RP Praga", "+420220400111",
        "czechy", "Dowód osobisty lub paszport + karta EKUZ. Brak kontroli na granicy (Strefa Schengen), ale dokument tożsamości trzeba mieć stale przy sobie.",
        "Ministerstvo vnitra ČR (CZ)", "https://mvcr.cz", "Dowód osobisty UE lub paszport; kontrola biletów w komunikacji miejskiej wymaga okazania ważnego biletu przed wejściem do strefy metra.",
        "Brak rozbieżności w dokumentach wjazdu. Czeskie służby zwrzają uwagę na wyrywkowe kontrole dokumentów w pociągach transgranicznych.",
        "💳 Wszędzie zapłacisz kartą (CZK). W praskich tramwajach i metrze są żółte automaty zbliżeniowe wewnątrz pojazdu."
    ),
    "DE": (
        "🇩🇪 Niemcy", "112", "Ambasada RP Berlin", "+4930223130",
        "niemcy", "Dowód osobisty lub paszport + karta EKUZ. MSZ RP ostrzega o tymczasowych kontrolach granicznych na wszystkich granicach lądowych Niemiec.",
        "Auswärtiges Amt / Bundespolizei (DE)", "https://auswaertiges-amt.de", "Dowód osobisty UE lub paszport wymagany podczas wyrywkowych kontroli Bundespolizei na przejściach granicznych i dworcach.",
        "⚠️ AKTYWNE KONTROLE GRANICZNE: Mimo Strefy Schengen Niemcy prowadzą kontrole na granicy z Polską — dokument musi być fizycznie przy sobie (mObywatel nie wystarcza za granicą!).",
        "💳 W mniejszych piekarniach i budkach z jedzeniem warto mieć 10–20 EUR w gotówce; bilety kolejowe kupisz w aplikacji DB."
    ),
    "AT": (
        "🇦🇹 Austria", "112", "Ambasada RP Wiedeń", "+43187015100",
        "austria", "Dowód osobisty lub paszport + karta EKUZ (w Austrii obowiązuje dopłata pacjenta do części świadczeń szpitalnych).",
        "BMEIA Außenministerium (AT)", "https://bmeia.gv.at", "Dowód osobisty UE lub paszport; w transporcie publicznym Wiednia obowiązują wysokie mandaty za brak skasowanego biletu.",
        "MSZ RP przypomina o współpłaceniu za usługi medyczne mimo posiadania karty EKUZ.",
        "💳 Wszędzie karta (EUR). Bilety na metro i tramwaje w Wiedniu kupisz w automatach na stacji lub w aplikacji WienMobil."
    ),
    "HU": (
        "🇭🇺 Węgry", "112", "Ambasada RP Budapeszt", "+3614138200",
        "wegry", "Dowód osobisty lub paszport + karta EKUZ. Zalecana rejestracja w systemie Odyseusz oraz polisa obejmująca transport medyczny.",
        "Konzuli Szolgálat (HU)", "https://mfa.gov.hu", "Dowód osobisty UE lub paszport; bilety w aplikacji BudapestGO wymagają zeskanowania kodu QR przy wejściu do pojazdu/metra.",
        "Brak rozbieżności w dokumentach wjazdu (Strefa Schengen).",
        "💳 Karta działa wszędzie (HUF) — nie wymieniaj forintów w kantorze na lotnisku. Bilety ZTM kupisz w aplikacji BudapestGO."
    ),
    "GR": (
        "🇬🇷 Grecja", "112", "Ambasada RP Ateny", "+302106797700",
        "grecja", "Dowód osobisty lub paszport + karta EKUZ. W sezonie letnim MSZ RP ostrzega przed zagrożeniem pożarowym i upałami (alerty 112 Greece).",
        "Civil Protection Greece / Gov.gr (GR)", "https://www.gov.gr", "Dowód osobisty UE lub paszport; obowiązkowa opłata klimatyczna w hotelach i apartamentach.",
        "Grecki system obrony cywilnej rozsyła obowiązkowe alerty SMS (Cell Broadcast 112) o pożarach i wichurach — należy bezwzględnie stosować się do poleceń ewakuacji.",
        "💳 Karta działa w większości miejsc (EUR), miej 10–15 EUR drobnych na mniejsze tawerny lub bilety autobusowe."
    ),
    "MT": (
        "🇲🇹 Malta", "112", "Ambasada RP Valletta", "+35621244306",
        "malta", "Dowód osobisty lub paszport + karta EKUZ. W ruchu drogowym obowiązuje ruch lewostronny.",
        "Ministry for Foreign Affairs Malta (MT)", "https://foreign.gov.mt", "Dowód osobisty UE lub paszport; brak dodatkowych formularzy wjazdowych dla obywateli UE.",
        "Brak rozbieżności w dokumentach wjazdu (Strefa Schengen).",
        "💳 W autobusach na Malcie płacisz kartą zbliżeniową bezpośrednio przy wejściu u kierowcy (EUR)."
    ),
    "NO": (
        "🇳🇴 Norwegia", "112", "Ambasada RP Oslo", "+4724110850",
        "norwegia", "Dowód osobisty lub paszport + karta EKUZ (Norwegia należy do Strefy Schengen i EOG, ale NIE jest w UE — obowiązuje limit celny na alkohol/tytoń).",
        "Regjeringen / UDI Norway (NO)", "https://udi.no", "Dowód osobisty UE lub paszport; surowe przepisy celne (aplikacja Toll) i wysokie koszty ratownictwa/leczenia bez polisy.",
        "⚠️ RÓŻNICA CELNA (POZA UE): Mimo Strefy Schengen obowiązują ścisłe limity celne na wwożone produkty oraz restrykcyjne przepisy dronowe.",
        "💳 Kraj bezgotówkowy (NOK) — 100% płatności kartą/Apple Pay/Google Pay, bilety w aplikacji Ruter / Vy."
    ),
    "PT": (
        "🇵🇹 Portugalia", "112", "Ambasada RP Lizbona", "+351213041410",
        "portugalia", "Dowód osobisty lub paszport + karta EKUZ. Zalecana rejestracja w systemie Odyseusz.",
        "Portal das Comunidades Portuguesas (PT)", "https://mne.gov.pt", "Dowód osobisty UE lub paszport; w Lizbonie i Porto obowiązuje miejski podatek turystyczny.",
        "Brak rozbieżności w dokumentach wjazdu (Strefa Schengen).",
        "💳 Wszędzie zapłacisz kartą (EUR); w historycznych tramwajach w Lizbonie warto mieć kartę komunikacyjną Viva Viagem / Navegante."
    ),
    "FR": (
        "🇫🇷 Francja", "112", "Ambasada RP Paryż", "+33143173422",
        "francja", "Dowód osobisty lub paszport + karta EKUZ. MSZ RP przypomina o najwyższym poziomie zagrożenia terrorystycznego (Vigipirate) i kontrolach na wybranych granicach.",
        "France Diplomatie / Ministère de l'Intérieur (FR)", "https://diplomatie.gouv.fr", "Dowód osobisty UE lub paszport; bagaż pozostawiony bez opieki na dworcu lub lotnisku jest natychmiast niszczony przez służby.",
        "⚠️ AKTYWNY PLAN VIGIPIRATE: Wzmożone kontrole bezpieczeństwa i patrole wojskowe w miejscach publicznych oraz na dworcach.",
        "💳 Wszędzie zapłacisz kartą/telefonem (EUR); bilety na metro w Paryżu kupisz bezpośrednio w telefonie (IDF Mobilités / Apple Wallet)."
    )
}

_MSZ_RSS_CACHE = None

def pobierz_komunikaty_msz_live():
    """Pobiera aktualne ostrzeżenia MSZ RP z oficjalnego kanału RSS gov.pl (z bezpiecznym fallbackiem offline)."""
    global _MSZ_RSS_CACHE
    if _MSZ_RSS_CACHE is not None:
        return _MSZ_RSS_CACHE
    wpisy = []
    try:
        r = requests.get("https://www.gov." + "pl/web/dyplomacja/informacje-dla-podrozujacych-rss", timeout=4)
        if r.status_code == 200 and "<item>" in r.text:
            root = ET.fromstring(r.text)
            for it in root.findall(".//item")[:25]:
                t = (it.findtext("title") or "").strip()
cd ~/loty_pro && cat << 'PYEOF' > src/travel_safety_data.py
import xml.etree.ElementTree as ET
import requests

KURS_OFFLINE = {"EUR": 4.30, "GBP": 5.45, "CZK": 0.172, "HUF": 0.0108, "NOK": 0.38, "SEK": 0.39, "DKK": 0.58, "CHF": 4.85}

MAPA_KODOW_KRAJOW = {
    "ALC":"ES","AGP":"ES","BCN":"ES","MAD":"ES","PMI":"ES","TFS":"ES","HISZPAN":"ES",
    "BGY":"IT","CIA":"IT","FCO":"IT","NAP":"IT","CTA":"IT","BRI":"IT","WŁOCH":"IT","WLOCH":"IT",
    "STN":"GB","LTN":"GB","LGW":"GB","LHR":"GB","MAN":"GB","BRYTAN":"GB","LONDYN":"GB",
    "PRG":"CZ","PRAG":"CZ","CZECH":"CZ","BER":"DE","DRS":"DE","DREZN":"DE","BERLIN":"DE","NIEMC":"DE",
    "VIE":"AT","WIED":"AT","AUSTRI":"AT","BUD":"HU","BUDAP":"HU","WĘGR":"HU","WEGR":"HU",
    "ATH":"GR","GRECJ":"GR","MLA":"MT","MALT":"MT","OSL":"NO","TRF":"NO","NORWEG":"NO",
    "LIS":"PT","OPO":"PT","PORTUGAL":"PT","BVA":"FR","ORY":"FR","CDG":"FR","NCE":"FR","FRANCJ":"FR","PARY":"FR"
}

INFO_KRAJE = {
    "ES": ("🇪🇸 Hiszpania", "112", "Konsulat RP Madryt/Barcelona", "+34913736605", "hiszpania",
           "Dowód osobisty lub paszport + karta EKUZ. Zalecana rejestracja w systemie Odyseusz.",
           "Ministerio del Interior (ES)", "https://interior.gob.es",
           "Dowód osobisty UE lub paszport; w hotelach obowiązek meldunkowy (skan dokumentu).",
           "Brak rozbieżności w dokumentach (Schengen). W Hiszpanii obowiązuje 4/5 poziom alertu antyterrorystycznego.",
           "💳 Wszędzie karta/telefon (EUR). W autobusach miejskich (np. Alicante/Malaga) płacisz kartą u kierowcy."),
    "IT": ("🇮🇹 Włochy", "112", "Konsulat RP Rzym/Mediolan", "+390636204300", "wlochy",
           "Dowód osobisty lub paszport + karta EKUZ. MSZ zaleca polisę KL (EKUZ nie pokrywa transportu do PL).",
           "Viaggiare Sicuri (IT)", "https://viaggiaresicuri.it",
           "Dowód osobisty UE lub paszport; obowiązkowy podatek turystyczny (tassa di soggiorno) w noclegach.",
           "MSZ RP podkreśla konieczność polisy ponad EKUZ; system IT podaje też alerty wulkaniczne (Etna) i strefy ZTL.",
           "💳 Kartą zbliżeniową odbijesz przejazd przy kasowniku w metrze i autobusie (Tap&Go)."),
    "GB": ("🇬🇧 Wielka Brytania", "999", "Konsulat RP Londyn/Manchester", "+442078228900", "wielkabrytania",
           "WYMAGANY PASZPORT (polski dowód NIE uprawnia do wjazdu!) + autoryzacja UK ETA. EKUZ tylko w nagłych wypadkach NHS.",
           "GOV.UK Border Force (UK)", "https://www.gov.uk",
           "Obowiązkowy paszport ważny przez cały pobyt + zatwierdzony cyfrowy wniosek ETA powiązany z paszportem.",
           "⚠️ ISTOTNA RÓŻNICA (POZA UE/SCHENGEN): Brak wjazdu na dowód osobisty (wymagany paszport + płatne UK ETA).",
           "💳 Gotówka zbędna (GBP). W metrze i autobusach w Londynie odbijasz zwykłą kartę bankową."),
    "CZ": ("🇨🇿 Czechy", "112", "Ambasada RP Praga", "+420220400111", "czechy",
           "Dowód osobisty lub paszport + karta EKUZ. Dokument tożsamości należy mieć stale przy sobie.",
           "Ministerstvo vnitra ČR (CZ)", "https://mvcr.cz",
           "Dowód osobisty UE lub paszport; bilet komunikacji trzeba skasować przed wejściem do strefy metra.",
           "Brak rozbieżności w dokumentach wjazdu (Strefa Schengen).",
           "💳 Wszędzie zapłacisz kartą (CZK). W tramwajach i metrze w Pradze są żółte automaty zbliżeniowe."),
    "DE": ("🇩🇪 Niemcy", "112", "Ambasada RP Berlin", "+4930223130", "niemcy",
           "Dowód osobisty lub paszport + karta EKUZ. MSZ RP ostrzega o kontrolach na wszystkich granicach lądowych DE.",
           "Auswärtiges Amt / Bundespolizei (DE)", "https://auswaertiges-amt.de",
           "Dowód osobisty UE lub paszport wymagany podczas wyrywkowych kontroli Bundespolizei na granicy i dworcach.",
           "⚠️ AKTYWNE KONTROLE GRANICZNE: Mimo Schengen wymagany fizyczny dokument (mObywatel nie działa za granicą!).",
           "💳 W małych piekarniach warto mieć 10–20 EUR gotówki; bilety kolejowe kupisz w aplikacji DB."),
    "AT": ("🇦🇹 Austria", "112", "Ambasada RP Wiedeń", "+43187015100", "austria",
           "Dowód osobisty lub paszport + karta EKUZ (obowiązuje dopłata pacjenta do części świadczeń szpitalnych).",
           "BMEIA Außenministerium (AT)", "https://bmeia.gv.at",
           "Dowód osobisty UE lub paszport; wysokie mandaty za brak skasowanego biletu w komunikacji miejskiej.",
           "MSZ RP przypomina o współpłaceniu za usługi medyczne mimo karty EKUZ.",
           "💳 Wszędzie karta (EUR). Bilety na metro w Wiedniu kupisz w automatach lub aplikacji WienMobil."),
    "HU": ("🇭🇺 Węgry", "112", "Ambasada RP Budapeszt", "+3614138200", "wegry",
           "Dowód osobisty lub paszport + karta EKUZ. Zalecana rejestracja w systemie Odyseusz.",
           "Konzuli Szolgálat (HU)", "https://mfa.gov.hu",
           "Dowód osobisty UE lub paszport; bilety w aplikacji BudapestGO wymagają skanowania kodu QR przy wejściu.",
           "Brak rozbieżności w dokumentach wjazdu (Strefa Schengen).",
           "💳 Karta działa wszędzie (HUF) — nie wymieniaj waluty w kantorze na lotnisku."),
    "GR": ("🇬🇷 Grecja", "112", "Ambasada RP Ateny", "+302106797700", "grecja",
           "Dowód osobisty lub paszport + karta EKUZ. Latem ostrzeżenia MSZ przed pożarami i upałami.",
           "Civil Protection Greece (GR)", "https://www.gov.gr",
           "Dowód osobisty UE lub paszport; obowiązkowa opłata klimatyczna w hotelach i apartamentach.",
           "Grecki system rozsyła obowiązkowe alerty SMS 112 o pożarach i wichurach — stosuj się do poleceń służb.",
           "💳 Karta działa w większości miejsc (EUR), miej 10–15 EUR drobnych na mniejsze tawerny lub autobusy."),
    "MT": ("🇲🇹 Malta", "112", "Ambasada RP Valletta", "+35621244306", "malta",
           "Dowód osobisty lub paszport + karta EKUZ. Obowiązuje ruch lewostronny.",
           "Ministry for Foreign Affairs (MT)", "https://foreign.gov.mt",
           "Dowód osobisty UE lub paszport; brak dodatkowych formularzy wjazdowych dla obywateli UE.",
           "Brak rozbieżności w dokumentach wjazdu (Strefa Schengen).",
           "💳 W autobusach na Malcie płacisz kartą zbliżeniową bezpośrednio przy wejściu u kierowcy (EUR)."),
    "NO": ("🇳🇴 Norwegia", "112", "Ambasada RP Oslo", "+4724110850", "norwegia",
           "Dowód osobisty lub paszport + karta EKUZ (Schengen/EOG, ale poza UE — ścisłe limity celne).",
           "Regjeringen / UDI Norway (NO)", "https://udi.no",
           "Dowód osobisty UE lub paszport; restrykcyjne przepisy celne (aplikacja Toll) i dronowe.",
           "⚠️ RÓŻNICA CELNA (POZA UE): Mimo Strefy Schengen obowiązują ścisłe limity celne na alkohol i tytoń.",
           "💳 Kraj bezgotówkowy (NOK) — 100% płatności kartą/telefonem, bilety w aplikacji Ruter / Vy."),
    "PT": ("🇵🇹 Portugalia", "112", "Ambasada RP Lizbona", "+351213041410", "portugalia",
           "Dowód osobisty lub paszport + karta EKUZ. Zalecana rejestracja w systemie Odyseusz.",
           "Portal das Comunidades (PT)", "https://mne.gov.pt",
           "Dowód osobisty UE lub paszport; w Lizbonie i Porto obowiązuje miejski podatek turystyczny.",
           "Brak rozbieżności w dokumentach wjazdu (Strefa Schengen).",
           "💳 Wszędzie zapłacisz kartą (EUR); w zabytkowych tramwajach w Lizbonie przydaje się karta Navegante."),
    "FR": ("🇫🇷 Francja", "112", "Ambasada RP Paryż", "+33143173422", "francja",
           "Dowód osobisty lub paszport + karta EKUZ. Najwyższy poziom alertu bezpieczeństwa (Vigipirate).",
           "France Diplomatie (FR)", "https://diplomatie.gouv.fr",
           "Dowód osobisty UE lub paszport; bagaż pozostawiony bez opieki jest natychmiast niszczony przez saperów.",
           "⚠️ AKTYWNY PLAN VIGIPIRATE: Wzmożone kontrole bezpieczeństwa na dworcach, lotniskach i przy zabytkach.",
           "💳 Wszędzie karta/telefon (EUR); bilety na metro w Paryżu kupisz w aplikacji IDF Mobilités.")
}

_MSZ_RSS_CACHE = None

def pobierz_komunikaty_msz_live():
    global _MSZ_RSS_CACHE
    if _MSZ_RSS_CACHE is not None:
        return _MSZ_RSS_CACHE
    wpisy = []
    try:
        r = requests.get("https://www.gov." + "pl/web/dyplomacja/informacje-dla-podrozujacych-rss", timeout=4)
        if r.status_code == 200 and "<item>" in r.text:
            root = ET.fromstring(r.text)
            for it in root.findall(".//item")[:25]:
                t = (it.findtext("title") or "").strip()
                lk = (it.findtext("link") or "").strip()
                if t:
                    wpisy.append((t, lk))
    except Exception:
        pass
    _MSZ_RSS_CACHE = wpisy
    return wpisy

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
