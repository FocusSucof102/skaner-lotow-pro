"""
Moduł: offline_translator.py
Opis: Dwustronny tłumacz podróżniczy z rotacją darmowych kont MyMemory (50 000 znaków/dzień na konto)
      oraz wbudowanym słownikiem offline działającym bez dostępu do internetu (metro, samolot, roaming).
"""
from deep_translator import MyMemoryTranslator, GoogleTranslator

# Lista zapasowych adresów e-mail dla MyMemory API (każdy daje 50 000 znaków/dzień)
TRANSLATOR_EMAILS = [
    "contact@omnia-node.local",
    "contact@omnia-node.local",
    "contact@omnia-node.local"
]

SLOWNIK_OFFLINE = {
    "gdzie jest dworzec": {"en": "Where is the train station?", "it": "Dov'è la stazione?", "es": "¿Dónde está la estación?", "de": "Wo ist der Bahnhof?"},
    "gdzie jest lotnisko": {"en": "Where is the airport?", "it": "Dov'è l'aeroporto?", "es": "¿Dónde está el aeropuerto?", "de": "Wo ist der Flughafen?"},
    "ile kosztuje bilet": {"en": "How much is a ticket?", "it": "Quanto costa il biglietto?", "es": "¿Cuánto cuesta el billete?", "de": "Wie viel kostet das Ticket?"},
    "pomocy": {"en": "Help!", "it": "Aiuto!", "es": "¡Ayuda!", "de": "Hilfe!"},
    "dziękuję": {"en": "Thank you", "it": "Grazie", "es": "Gracias", "de": "Danke"},
    "przepraszam": {"en": "Excuse me / Sorry", "it": "Scusi / Mi dispiace", "es": "Perdón / Disculpe", "de": "Entschuldigung"},
    "słucham": {"en": "I'm listening", "it": "Ascolto", "es": "Escucho", "de": "Ich höre zu"},
    "tak": {"en": "Yes", "it": "Sì", "es": "Sí", "de": "Ja"},
    "nie": {"en": "No", "it": "No", "es": "No", "de": "Nein"}
}

def tlumacz_tekst(txt, sl="pl", tl="en"):
    """Dokumentacja funkcji tlumacz_tekst."""
    t_low = txt.strip().lower().rstrip("?!.")
    if sl == "pl" and t_low in SLOWNIK_OFFLINE and tl in SLOWNIK_OFFLINE[t_low]:
        return SLOWNIK_OFFLINE[t_low][tl] + " (offline)"
    map_mm = {"pl": "pl-PL", "en": "en-GB", "it": "it-IT", "es": "es-ES", "de": "de-DE"}
    for mail in TRANSLATOR_EMAILS:
        try:
            wyn = MyMemoryTranslator(source=map_mm.get(sl, sl), target=map_mm.get(tl, tl), email=mail).translate(txt)
            if wyn and "MYMEMORY WARNING" not in wyn.upper():
                return wyn
        except Exception:
            continue
    try:
        return GoogleTranslator(source=sl, target=tl).translate(txt)
    except Exception:
        return f"⚠️ Tryb offline (brak zwrotu w słowniku): {txt}"
