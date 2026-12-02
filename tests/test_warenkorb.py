
import pytest

from bestelo.produkte import Produkt
from bestelo.warenkorb import Warenkorb

from bestelo.fehler import WarenkorbLeerError, ProduktNichtGefundenError 

from bestelo.kunden import Kunde


def test_hinzufuegen_mengen():
    warenkorb = Warenkorb()
    produkt1 = Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel")
    produkt2 = Produkt("P-1002", "Mineralwasser 12 x 1 l", 7.50, "Getränke")

    warenkorb.hinzufuegen(produkt1, menge=2) 
    warenkorb.hinzufuegen(produkt1, menge=1)
    warenkorb.hinzufuegen(produkt2, menge=1)

    assert len(warenkorb) == 2 # Es sollten 2 verschiedene Produkte im Warenkorb sein
    assert warenkorb.stueckzahl == 4 # Die Gesamtanzahl der Produkte im Warenkorb sollte 4 sein
    assert warenkorb.netto == round(3 * produkt1.nettopreis + 1 * produkt2.nettopreis, 2)
    
    assert dict(warenkorb) == {produkt1: 3, produkt2: 1}
    
    
def test_hash_gleiche_artikelnummer(): 
    # Testet, ob zwei Produkte mit derselben Artikelnummer denselben Hashwert haben und als gleich betrachtet werden.
    
    produkt1 = Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel")
    produkt2 = Produkt("P-1001", "Anderer Kaffee", 5.00, "Lebensmittel")

    assert hash(produkt1) == hash(produkt2)
    assert produkt1 == produkt2
    assert len(set([produkt1, produkt2])) == 1  
    # Beide Produkte sollten als dasselbe Produkt betrachtet werden
    # set() sollte nur ein Element enthalten, da sie als gleich betrachtet werden.
    
def test_entfernen_aus_warenkorb():
    warenkorb = Warenkorb() # Erstellt einen neuen Warenkorb
    produkt1 = Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel")
    produkt2 = Produkt("P-1002", "Mineralwasser 12 x 1 l", 7.50, "Getränke")

    warenkorb.hinzufuegen(produkt1, menge=2) 
    warenkorb.hinzufuegen(produkt2, menge=1)

    warenkorb.entfernen(produkt1)  # Entfernt 1 Stück von Produkt1 (Kaffee)

    assert len(warenkorb) == 1
    assert warenkorb.stueckzahl == 1
    assert produkt1 not in warenkorb  # Überprüft, ob Produkt1 nicht mehr im Warenkorb ist
    assert produkt2 in warenkorb  # Überprüft, ob Produkt2 noch im Warenkorb ist
    assert dict(warenkorb) == {produkt2: 1}

    with pytest.raises(ProduktNichtGefundenError):
        warenkorb.entfernen(produkt1) 
        # Entfernt Kaffee erneut, was einen Fehler auslösen sollte, da es nicht mehr im Warenkorb ist.
    
def test_menge_null_wirft_fehler():
    warenkorb = Warenkorb()
    produkt = Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel")

    # Testet, ob das Hinzufügen eines Produkts mit Menge 0 einen ValueError auslöst
    with pytest.raises(ValueError):
        warenkorb.hinzufuegen(produkt, menge=0)  # Menge 0 sollte einen ValueError auslösen
        
def test_bestellen():
    
    warenkorb = Warenkorb()
    kunde = Kunde(1001, "Testkunde", "testkunde@example.com") # Erstellt einen Testkunden mit Kundennummer 1001, Name "Testkunde" und E-Mail "
    
    produkt1 = Produkt("P-1001", "Kaffeebohnen 500 g", 8.90, "Lebensmittel")
    produkt2 = Produkt("P-1002", "Mineralwasser 12 x 1 l", 7.50, "Getränke")
    
    warenkorb.hinzufuegen(produkt1, menge=3) # 3 Kaffee 
    warenkorb.hinzufuegen(produkt2, menge=1) # 1 Mineralwasser
    
    bestellung = warenkorb.bestellen(kunde) 
    # Erstellt eine Bestellung aus dem Warenkorb für den angegebenen Kunden
    
    assert bestellung.status == "offen"  # Überprüft, ob der Status der Bestellung "offen" ist
    assert bestellung.kunde == kunde  # Überprüft, ob der Kunde der Bestellung korrekt ist
    assert len(bestellung) == 2  # Überprüft, ob die Bestellung 2 Positionen hat
    
    
    # zwei Bestellungen jeweils mit 2 Positionen (Index 0 1)
    assert bestellung.positionen[0].produkt == produkt1  # Kaffee sollte die erste Position sein
    assert bestellung.positionen[0].menge == 3  
    assert bestellung.positionen[1].produkt == produkt2  # Mineralwasser sollte die zweite Position sein
    assert bestellung.positionen[1].menge == 1  
    assert len(warenkorb) == 0  # Der Warenkorb sollte nach der Bestellung leer sein
    assert bestellung.brutto_summe == 37.50 
    

def test_leerer_warenkorb():
    
    warenkorb = Warenkorb()
    kunde = Kunde(1002, "Textkunde", "testkunde@example.com")
    
    with pytest.raises(WarenkorbLeerError):
        warenkorb.bestellen(kunde)
    