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
        self._pfad = Path(self._pfad)
        self._kunden = {}

    
    def hinzufuegen(self, kunde):
         testnummer = kunden.kundennummer  
        if testnummer in self.kunde:
            raise KundeExistiertBereitsError(testnummer)
        self.kunde[testnummer] = kunde

        