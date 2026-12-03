from pathlib import Path 
import json
from tempfile import TemporaryDirectory
from bestelo.kunden import Privatkunde, Geschaeftskunde, Verein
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
       raise DatenfehlerError(f"Unbekannter Kundentyp: {typename}") from fehler
   return klasse(**kopie)    


class KundenRepository:

    def __init__(self, pfad):
        self._pfad = Path(pfad)
        self._kunden = {} #leeres dictionary um später speichern zu können

    
    def hinzufuegen(self, kunde): # fügt kunden hinzu und überprüft ob dieser schon existiert 
        testnummer = kunde.kundennummer  
        if testnummer in self._kunden:
           raise KundeExistiertBereitsError(testnummer) #wenn kunde existiert gibt es eine fehlermeldung heraus
        self._kunden[testnummer] = kunde 

    def holen(self, kundennummer):
        try:
            return self._kunden[kundennummer]
        except KeyError as fehler:
            raise KundeNichtGefundenError(kundennummer) from fehler

    def alle(self) ->list:
        return [self._kunden[nr] for nr in sorted(self._kunden)] #gibt kunden sortiert aus

    def naechste_kundennummer(self) ->int:
        if self._kunden == {}:
            return 1000
        else:      
            return max(self._kunden)+1    

    def __len__(self) -> int:
        return len(self._kunden) # gibt anzahl der Kunden/länge der liste aus

    def __contains__(self, kundennummer):
        return kundennummer in self._kunden

    def entfernen(self, kundennummer: int) -> None:
        """Entfernt einen Kunden aus dem Repository im Speicher."""
        try:
            del self._kunden[kundennummer]
        except KeyError as fehler:
            raise KundeNichtGefundenError(kundennummer) from fehler

    def sichern(self) -> None:
        """Ersetzt die Kundendatei erst nach vollständigem Schreiben."""
        daten = [kunde.als_dict() for kunde in self.alle()]
        with TemporaryDirectory(dir=self._pfad.parent) as ordner:
            temporaerer_pfad = Path(ordner) / self._pfad.name
            temporaerer_pfad.write_text(
                json.dumps(daten, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            temporaerer_pfad.replace(self._pfad)
    
    def laden(self) ->int:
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
        return [self._produkte[nr] for nr in sorted(self._produkte)] #gibt Produkte nach artikelnummer sortiert
                                                                     #aus   
    def __len__(self) ->int:
        return len(self._produkte) #gibt anzahl der  Produkte im Sortiment aus

    def __iter__(self):
        return iter(self._produkte.values()) #iteriert über alle Produkte im Sortiment               
                     