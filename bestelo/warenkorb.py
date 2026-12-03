

from typing import Iterator

from bestelo.fehler import ProduktNichtGefundenError, WarenkorbLeerError

from bestelo.bestellungen import Bestellung

class Warenkorb:
    def __init__(self):
        
        self._artikel = {}
        
    def hinzufuegen(self, produkt, menge=1):
    
        """Fügt ein Produkt dem Warenkorb hinzu oder erhöht die Menge, wenn es bereits vorhanden ist.""" 
        
        if menge < 1:
            raise ValueError("Menge muss mindestens 1 sein")
        
        if produkt in self._artikel:
            self._artikel[produkt] += menge # Erhöht die Menge des Produkts, wenn es bereits im Warenkorb ist
        else:
            self._artikel[produkt] = menge # Fügt das Produkt dem Warenkorb hinzu, wenn es noch nicht vorhanden ist
            
    def entfernen(self, produkt):
        """Entfernt ein Produkt aus dem Warenkorb."""
        if produkt in self._artikel:
            del self._artikel[produkt] 
            # del self._artikel[produkt] entfernt das Produkt aus dem Dictionary _artikel
        else:
            raise ProduktNichtGefundenError(produkt.artikelnummer) # Wirft einen Fehler, wenn das Produkt nicht im Warenkorb gefunden wird.
        
    def __len__(self) -> int:
        """Gibt die Anzahl der verschiedenen Produkte im Warenkorb zurück."""
        return len(self._artikel)
    
    @property
    def stueckzahl(self) -> int:
        """Gibt die Gesamtanzahl der Produkte im Warenkorb zurück."""
        return sum(self._artikel.values()) # sum(self._artikel.values()) summiert die Mengen aller Produkte im Warenkorb und gibt die Gesamtanzahl zurück.
    
    
    @property
    def netto(self) -> float:
        """Gibt die Nettosumme aller Produkte im Warenkorb zurück."""
        return round(sum(produkt.nettopreis * menge for produkt, menge in self._artikel.items()), 2)
        # sum(produkt.nettopreis * menge for produkt, menge in self._artikel.items()) berechnet die Nettosumme aller Produkte im Warenkorb, 
        # indem es den Nettopreis jedes Produkts mit seiner Menge multipliziert und die Ergebnisse summiert und round(..., 2) rundet die Summe auf zwei Dezimalstellen.
        #gesamt = 0
        # for produkt, menge in self._artikel.items():
        #     gesamt = gesamt + produkt.nettopreis * menge
        # return round(gesamt, 2)
        
    def __contains__(self, produkt) -> bool:
        """Überprüft, ob ein Produkt im Warenkorb enthalten ist."""
        return produkt in self._artikel 

    # wenn z.B. produkt in warenkorb: ... True zurückgibt, wenn das Produkt im Warenkorb ist, sonst False.
    
    def __iter__(self) -> Iterator:
        """Gibt die Produkte mit ihren Mengen zurück."""
        return iter(self._artikel.items()) 
        # iter(self._artikel.items()) gibt einen Iterator über die Schlüssel-Wert-Paare (Produkt, Menge) im Dictionary _artikel zurück, 
        # sodass man über die Produkte im Warenkorb iterieren kann.
        
    def bestellen(self, kunde, rabattregel=None) -> Bestellung:
        """Erstellt eine Bestellung für den Kunden mit den Produkten im Warenkorb und wendet optional eine Rabattregel an."""
        
        if not self._artikel:
            raise WarenkorbLeerError() # Wirft einen Fehler, wenn der Warenkorb leer ist.
        bestellung = Bestellung(kunde, rabattregel=rabattregel) # erstellt eine neue Bestellung für den angegebenen Kunden.
        
        for produkt, menge in self._artikel.items(): # iteriert über die Produkte und ihre Mengen im Warenkorb
            bestellung.hinzufuegen(produkt, menge) # fügt jedes Produkt mit der entsprechenden Menge zur Bestellung hinzu
            
            
        self._artikel.clear() # leert den Warenkorb, nachdem die Bestellung erstellt wurde.
            
        return bestellung # gibt die erstellte Bestellung zurück
       
        # self._artikel.remove() wird beispielsweise bei Listen verwendet.
        # self._artikel.clear() del entfernt einen bestimmten Eintrag aus einem Dictionary.
        # self._artikel.delete() clear() entfernt alle Einträge aus einem Dictionary.