"""Konsolen-Demo: python -m bestelo   → Person 5 (Abschnitt 5.5)"""

import tempfile
from pathlib import Path
from bestelo.bestellungen import Bestellung
from bestelo.kunden import Geschaeftskunde, Privatkunde, Verein
from bestelo.produkte import Produkt
from bestelo.repository import KundenRepository
from bestelo.fehler import BesteloError
from bestelo.rabatte import BesterRabett, KundenRabatt, Mengenrabatt
from bestelo.warenkorb import Warenkorb
from bestelo.zahlung import Kreditkarte, Rechnung

"""Pfad zur CSV-Datei"""
CSV_PFAD = Path(__file__).parent / "daten" / "produkte.csv"




def beleg_drucken(bestellung: Bestellung) -> None:
    print("=" * 55)
    print(f"Bestellung {bestellung.bestellnummer} ({bestellung.status})")
    print(bestellung.kunde.begruessung())
    print("-" * 55)


    for pos in bestellung.positionen:
        print(f"{pos.produkt.bezeichnung:<30} "
              f"{pos.menge} x {pos.produkt.nettopreis:.2f} € "
              f"{pos.netto:.2f} € netto")
        
    print("-" * 55)
    print(f"{'Netto:':<16}{bestellung.netto_summe:>9.2f} €")
    print(f"{'Rabatt:':<16}{bestellung.rabatt_betrag:>9.2f} €")
    print(f"{'Netto nach Rabatt:':<16}{bestellung.netto_nach_rabatt:>9.2f} €")
    print(f"{'MwSt.:':<16}{bestellung.mwst_betrag:>9.2f} €")
    print(f"{'Brutto:':<16}{bestellung.brutto_summe:>9.2f} €")
    print("=" * 55)


def main() -> None:
    """ 1. Produkte laden und nach Preis sortiert ausgeben"""
    produkte = Produkt.aus_csv_datei(CSV_PFAD)
    print("Sortiment (nach Preis):")
    for p in sorted(produkte, key=lambda x: x.nettopreis):
        print(f"  {p.bezeichnung} - {p.nettopreis:.2f} € netto")
    print()

    """2. Kunden anlegen"""
    kunde1 = Privatkunde(1001, "Anna Müller", "anna@beispiel.de", 1995, stammkunde=True)
    kunde2 = Geschaeftskunde(1002, "Ben Schmidt", "ben@schmidt-it.de", "Schmidt IT GmbH", "DE123456789")
    kunde3 = Verein(1003, "SV Mustersstadt", "info@sv-musterstadt.de", "VR 12345", gemeinnuetzig=True)

    """3. Erste Bestellung (Kunde 2)"""
    bestellung1 = Bestellung(kunde2)
    
    """Produkte für die Bestellung heraussuchen"""
    kaffee = next(p for p in produkte if "Kaffee" in p.bezeichnung)
    wasser = next(p for p in produkte if "Mineralwasser" in p.bezeichnung)
    
    bestellung1.hinzufuegen(kaffee, 3)
    bestellung1.hinzufuegen(wasser, 6)

    bestellung1.abschliessen()
    beleg_drucken(bestellung1)

    """ 4. Zweite offene Bestellung (Kunde 3)"""
    bestellung2 = Bestellung(kunde3)
    saft = next(p for p in produkte if "Orangensaft" in p.bezeichnung)
    bestellung2.hinzufuegen(saft, 24)

    print(bestellung2)
    
    """Kurze Zusammenfassung für Bestellung 2 ausgeben"""
    anzahl = len(bestellung2.positionen)
    print(f"Bestellung B-0002 (offen) für SV Mustersstadt: {anzahl} Position(en), 75.97 € brutto")

    # Schmidt-IT_Bestellung per Rechnung bezahlen
    print (bestellung1.bezahlen(Rechnung(zahlungsziel_tage=30)))

    # Anna kauft 12x Mineralwasser mit BesterRabatt und zahlt per Kreditkarte
    korb = Warenkorb()
    korb.hinzufuegen(wasser, 12)
    print(f"Warenkorb: {len(korb)} Produk(e), {korb.stueckzahl} Stück, {korb.netto:.2f} € netto")

    regel = BesterRabatt([KundenRabatt() , Mengenrabatt()])
    bestellung3 = korb.bestellen(kunde1, regel)
    bestellung3.abschliessen()
    beleg_drucken(bestellung3)

    karte = Kreditkarte("Anna Müller", "4111 1111 1111 4242")
    print(karte.bezahlen(bestellung3.brutto_summe))

    # Nach Abschluss nicht mehr änderbar -> BesteloError abfangen
    try:
        bestellung3.hinzufuegen(wasser)
    except BesteloError as fehler:
        print(f"Fehler: {fehler}")           

    with tempfile.TemporaryDirectory() as ordner:
        pfad = Path(ordner) /"kunden.json"
        repo = KundenRepository(pfad)
        repo.hinzufuegen(kunde1)  
        repo.hinzufuegen(kunde2)
        repo.hinzufuegen(kunde3)
        repo.sichern()

        neu = KundenRepository(pfad)
        anzahl = neu.laden()
        print(anzahl, "Kunden gespeichert und wieder geladen")
        print(repr(neu.holen(1002)))


if __name__ == "__main__":
    main()