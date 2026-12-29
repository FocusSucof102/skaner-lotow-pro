"""Wtyczka 100-letniego indeksu cen biletow lotniczych Viator (W3C-PROV-O / FAIR / SHA3-512)."""
import os
import sys

def zapisz_okazje_40y(wyniki: list) -> None:
    """Zapisuje najtansze znalezione oferty lotnicze w kapsule 100-letniej z analiza Z-Score ceny."""
    try:
        omnia_d = os.path.expanduser("~/omnia")
        if omnia_d not in sys.path:
            sys.path.insert(0, omnia_d)
        from scientific_capsule_40y import append_scientific_capsule
        loty = [w for w in wyniki if w.get("kod") != "BUS" and w.get("razem")]
        for w in sorted(loty, key=lambda x: float(x.get("razem", 9999)))[:5]:
            cel = str(w.get("kod", "UNK"))
            cena = float(w.get("razem", 0))
            append_scientific_capsule(
                archive_name="viator_fares_40y",
                domain="VIATOR_AVIATION_INDEX",
                series_id=f"fare_WRO_{cel}",
                co_mierzy="Całkowity koszt podróży lotniczej w obie strony z doliczonym dojazdem na lotnisko",
                jednostka_si="polski złoty [PLN] (cena całkowita RT)",
                punkt_odniesienia="Historyczna średnia krocząca trasy WRO -> cel; Z-Score <= -1.5 sigma = okazja cenowa",
                jak_mierzy="Agregacja taryf z Google Travel Explore skorygowana o koszty transferu lokalnego",
                skad_dane=f"SerpApi Google Travel Explore (trasa: {w.get('start','WRO')} -> {cel})",
                primary_value=cena,
                payload={"cel": w.get("cel"), "kod": cel, "wylot": w.get("wylot"), "powrot": w.get("powrot"), "razem_pln": cena, "linia": w.get("linia")},
                ambient_context={"typ_okna": w.get("typ")},
            )
    except Exception:
        pass
