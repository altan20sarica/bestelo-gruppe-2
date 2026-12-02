from pathlib import Path
from threading import Lock

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from bestelo.bestellungen import Bestellung
from bestelo.fehler import (
    BestellstatusError,
    KundeExistiertBereitsError,
    KundeNichtGefundenError,
    ProduktNichtGefundenError,
    WarenkorbLeerError,
)
from bestelo.kunden import Privatkunde
from bestelo.repository import KundenRepository, Sortiment
from bestelo.warenkorb import Warenkorb

DATENORDNER = Path(__file__).resolve().parent / "daten"

app = FastAPI(title="Bestelo")
sortiment = Sortiment.aus_csv(DATENORDNER / "produkte.csv")
kunden = KundenRepository(DATENORDNER / "kunden.json")
kunden.laden()
bestellungen: dict[str, Bestellung] = {}
_sperre = Lock()

class PrivatkundeEingabe(BaseModel):
    """Beschreibt Eingabedaten für einen neuen Privatkunden"""
    kundennummer: int = Field(ge=1000)
    name: str = Field(min_length=1)
    email: str
    geburtsjahr: int
    stammkunde: bool = False


class PositionEingabe(BaseModel):
    """Beschreibt Artikelnummer und Menge einer Bestellung"""
    artikelnummer: str
    menge: int = Field(ge=1)


class BestellungEingabe(BaseModel):
    """Kundennummer und mindestens eine Bestellposition erfassen"""
    kundennummer: int = Field(ge=1000)
    positionen: list[PositionEingabe] = Field(min_length=1)

def bestellung_als_dict(bestellung: Bestellung) -> dict:
    """Bestelldaten und Beträge für API antwort vorbereiten"""
    return {
        "bestellnummer": bestellung.bestellnummer,
        "kundennummer": bestellung.kunde.kundennummer,
        "status": bestellung.status,
        "positionen": [
            {
                "artikelnummer": position.produkt.artikelnummer,
                "bezeichnung": position.produkt.bezeichnung,
                "menge": position.menge,
                "netto": position.netto,
            }
            for position in bestellung.positionen
        ],
        "netto_summe": bestellung.netto_summe,
        "rabatt_betrag": bestellung.rabatt_betrag,
        "mwst_betrag": bestellung.mwst_betrag,
        "brutto_summe": bestellung.brutto_summe,
    }


@app.get("/produkte")
def produkte_auflisten() -> list[dict]:
    """Gibt Sortiment mit Netto und Bruttopreis zurück"""
    return [
        {
            "artikelnummer": produkt.artikelnummer,
            "bezeichnung": produkt.bezeichnung,
            "kategorie": produkt.kategorie,
            "nettopreis": produkt.nettopreis,
            "bruttopreis": produkt.bruttopreis,
        }
        for produkt in sortiment.alle()
    ]

@app.get("/kunden")
def kunden_auflisten() -> list[dict]:
    """Alle Kunden aus dem repository als liste zurück geben"""
    with _sperre:
        return [kunde.als_dict() for kunde in kunden.alle()]


@app.get("/kunden/{kundennummer}", responses={404: {"description": "Kunde unbekannt"}})
def kunde_holen(kundennummer: int) -> dict:
    """Kunde anhand Kundennummer suchen"""
    try:
        with _sperre:
            return kunden.holen(kundennummer).als_dict()
    except KundeNichtGefundenError as fehler:
        raise HTTPException(status_code=404, detail=str(fehler)) from fehler


@app.post("/kunden", status_code=201, responses={409: {"description": "Nummer vergeben"}})
def kunde_anlegen(eingabe: PrivatkundeEingabe) -> dict:
    """Privatkunden anlegen und speichern im kundenrepository"""
    try:
        kunde = Privatkunde(**eingabe.model_dump())
    except ValueError as fehler:
        raise HTTPException(status_code=422, detail=str(fehler)) from fehler

    with _sperre:
        try:
            kunden.hinzufuegen(kunde)
        except KundeExistiertBereitsError as fehler:
            raise HTTPException(status_code=409, detail=str(fehler)) from fehler

        try:
            kunden.sichern()
        except OSError as fehler:
            kunden.entfernen(kunde.kundennummer)
            raise HTTPException(
                status_code=500, detail="Kundendatei konnte nicht gespeichert werden"
            ) from fehler

    return kunde.als_dict()


@app.post(
    "/bestellungen",
    status_code=201,
    responses={404: {"description": "Kunde oder Produkt unbekannt"}},
)
def bestellung_anlegen(eingabe: BestellungEingabe) -> dict:
    """Bestellung erstellen aus dem warenkorb und abschliesßt diese ab"""
    try:
        with _sperre:
            kunde = kunden.holen(eingabe.kundennummer)
            korb = Warenkorb()
            for position in eingabe.positionen:
                produkt = sortiment.holen(position.artikelnummer)
                korb.hinzufuegen(produkt, position.menge)

            bestellung = korb.bestellen(kunde)
            bestellung.abschliessen()
            daten = bestellung_als_dict(bestellung)
            bestellungen[bestellung.bestellnummer] = bestellung
            return daten
    except (KundeNichtGefundenError, ProduktNichtGefundenError) as fehler:
        raise HTTPException(status_code=404, detail=str(fehler)) from fehler
    except (WarenkorbLeerError, BestellstatusError, ValueError) as fehler:
        raise HTTPException(status_code=422, detail=str(fehler)) from fehler


@app.get(
    "/bestellungen/{bestellnummer}",
    responses={404: {"description": "Bestellung unbekannt"}},
)
def bestellung_holen(bestellnummer: str) -> dict:
    """Bestellung zur angegebenen Bestellnummer zurückgeben"""
    try:
        bestellung = bestellungen[bestellnummer]
    except KeyError as fehler:
        raise HTTPException(
            status_code=404, detail=f"Bestellung {bestellnummer} nicht gefunden"
        ) from fehler
    return bestellung_als_dict(bestellung)