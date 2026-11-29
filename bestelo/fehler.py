

class BesteloError(Exception):
    """Base class for all exceptions raised by Bestelo."""


class KundeNichtGefundenError(BesteloError):

    def __init__(self, kundennummer: int):
        super().__init__(f"Kunde {kundennummer} nicht gefunden")
        self.kundennummer = kundennummer
    
        """super().__init__ übergibt die Fehlermeldung an die Elternklasse."""
        
        
class KundeExistiertBereitsError(BesteloError):
    def __init__(self, kundennummer: int): 
        super().__init__(f"Kunde {kundennummer} existiert bereits")
        self.kundennummer = kundennummer
        
class ProduktNichtGefundenError(BesteloError):
    def __init__(self, artikelnummer: str):
        super().__init__(f"Produkt {artikelnummer} nicht gefunden")
        self.artikelnummer = artikelnummer
        

class BestellstatusError(BesteloError):
    def __init__(self, bestellnummer: str, meldung: str):
        super().__init__(f"{bestellnummer}: {meldung}")
        self.bestellnummer = bestellnummer
        self.meldung = meldung
        
class WarenkorbLeerError(BesteloError):
    def __init__(self):
        super().__init__("Der Warenkorb ist leer")
        
class ZahlungAbgelehntError(BesteloError):
    pass
    

class DatenfehlerError(BesteloError):
    pass
   
        
        
        
# fehler = KundeNichtGefundenError(4711)
# print(str(fehler))  
# print (fehler.kundennummer) 

# fehler = KundeExistiertBereitsError(1001)
# print(str(fehler))
# print(fehler.kundennummer)
        
# fehler = ProduktNichtGefundenError("P-9999")
# print(str(fehler))  
# print(fehler.artikelnummer)
        
# fehler = BestellstatusError("B-0003", "Bestellung ist nicht mehr offen")
# print(str(fehler))

# fehler = ZahlungAbgelehntError("Kreditkarte wurde abgelehnt")
# print(str(fehler))

        