from pathlib import Path 
import json
from bestelo.kunden import Kunde, Privatkunde, Geschaeftskunde, Verein
from bestelo.fehler import DatenfehlerError, KundenichtGefundenError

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


class KundenRepository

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
        with open(self._pfad, "r", encoding="utf-8") as datei:
            daten = json.load(datei)
        try:
            return json.load
        except KeyError as fehler:
            raise JSONDecodeError
            return  
        for eintrag in daten:
            self.hinzufuegen(kunde_aus_dict(eintrag))
        return len(daten)     
                     