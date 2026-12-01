from pathlib import Path 
import json
from bestelo.kunden import Kunde, Privatkunde, Geschaeftskunde, Verein
from bestelo.fehler import DatenfehlerError, KundeNichtGefundenError,KundeExistiertBereitsError,ProduktNichtGefundenError
from bestelo.produkte import Produkt

KUNDENTYPEN = {"Privatkunde": Privatkunde,
               "Geschaeftskunde": Geschaeftskunde,
                "Verein": Verein }

def kunde_aus_dict(daten):
   kopie = daten.copy()
   typename = kopie.pop("typ") 
   try:
       klasse = KUNDENTYPEN[typename]
   except KeyError as fehler:
       raise DatenFehlerError(f"Unbekannter Kundentyp: {typename}") from fehler
   return klasse(**kopie)    


class KundenRepository:

    def __init__(self, pfad):
        self._pfad = Path(pfad)
        self._kunden = {}

    
    def hinzufuegen(self, kunde):
        testnummer = kunde.kundennummer  
        if testnummer in self._kunden:
           raise KundeExistiertBereitsError(testnummer)
        self._kunden[testnummer] = kunde

    def holen(self, kundennummer):
        try:
            return self._kunden[kundennummer]
        except KeyError as fehler:
            raise KundeNichtGefundenError(kundennummer) from fehler

    def alle(self):
        return [self._kunden[nr] for nr in sorted(self._kunden)]

    def naechste_kundennummer(self):
        if self._kunden == {}:
            return 1000
        else:      
            return max(self._kunden)+1    

    def __len__(self):
        return len(self._kunden)

    def __contains__(self, kundennummer):
        return kundennummer in self._kunden

    def sichern(self):
        daten = [kunde.als_dict() for kunde in self.alle()]
        with open(self._pfad, "w", encoding="utf-8") as datei:
            json.dump(daten, datei, ensure_ascii=False, indent=2) 
    
    def laden(self):
        if not self._pfad.exists():
            return 0
        try:
            with open(self._pfad, "r", encoding="utf-8") as datei:
                daten = json.load(datei)
            kunden = [kunde_aus_dict(kunde) for kunde in daten]  
        except (json.JSONDecodeError,KeyError,TypeError,ValueError) as fehler:
            raise DatenfehlerError ("Datei ist beschaedigt") from fehler
        for kunde in kunden:
            self.hinzufuegen(kunde)
        return len(kunden)

class Sortiment:
    def __init__(self,produkte):
        self._produkte = {produkt.artikelnummer: produkt for produkt in produkte }

    @classmethod
    def aus_csv(cls,pfad):
        return cls(Produkt.aus_csv_datei(pfad))

    def holen(self,artikelnummer):
        try:
            return self._produkte[artikelnummer]
        except KeyError as fehler:
            raise ProduktNichtGefundenError(artikelnummer) from fehler

    def alle(self):
        return [self._produkte[nr] for nr in sorted(self._produkte)]

    def __len__(self):
        return len(self._produkte)

    def __iter__(self):
        return iter(self._produkte.values())              
                     