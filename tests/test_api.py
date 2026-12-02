from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from bestelo import api
from bestelo.bestellungen import Bestellung
from bestelo.kunden import Geschaeftskunde, Privatkunde
from bestelo.repository import KundenRepository

@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    """Testclient mit eigenem Kunden-repository und Bestellzähler einrichten"""
    repo = KundenRepository(tmp_path / "kunden.json")
    repo.hinzufuegen(
        Privatkunde(1001, "Anna Müller", "anna@example.com", 1995, stammkunde=True)
    )
    repo.hinzufuegen(
        Geschaeftskunde(
            1002, "Ben Schmidt", "ben@example.com",
            "Schmidt IT GmbH", "DE123456789", zahlungsziel_tage=30,
        )
    )
    monkeypatch.setattr(api, "kunden", repo)
    monkeypatch.setattr(api, "bestellungen", {})
    monkeypatch.setattr(Bestellung, "_naechste_nummer", 1)
    with TestClient(api.app) as testclient:
        yield testclient


BEISPIELPOSITIONEN = [
    {"artikelnummer": "P-1001", "menge": 3},
    {"artikelnummer": "P-1002", "menge": 6},
]

NEUER_KUNDE = {
    "kundennummer": 1003,
    "name": "Mia Weber",
    "email": "mia@example.com",
    "geburtsjahr": 1998,
}

def test_produkte(client: TestClient) -> None:
    """Anzahl der Produkte und die Daten des ersten Produkts prüfen"""
    antwort = client.get("/produkte")
    assert antwort.status_code == 200
    produkte = antwort.json()
    assert len(produkte) == 6
    assert produkte[0] == {
        "artikelnummer": "P-1001",
        "bezeichnung": "Kaffeebohnen 500 g",
        "kategorie": "Lebensmittel",
        "nettopreis": 8.90,
        "bruttopreis": 9.52,
    }

def test_kunde_holen(client: TestClient) -> None:
    """Abruf eines bekannten und unbekannten Kunden prüfen"""
    antwort = client.get("/kunden/1002")
    assert antwort.status_code == 200
    assert antwort.json()["firmenname"] == "Schmidt IT GmbH"

    antwort = client.get("/kunden/4711")
    assert antwort.status_code == 404
    assert antwort.json() == {"detail": "Kunde 4711 nicht gefunden"}

def test_kunde_anlegen_und_speichern(client: TestClient, tmp_path: Path) -> None:
    """Prüfen ob Kunde gespeichert ist und doppelte Nummern abgelegt werden"""
    vorher = client.get("/kunden")
    assert vorher.status_code == 200
    assert len(vorher.json()) == 2

    antwort = client.post("/kunden", json=NEUER_KUNDE)
    assert antwort.status_code == 201
    assert antwort.json() == {**NEUER_KUNDE, "typ": "Privatkunde", "stammkunde": False}
    assert len(client.get("/kunden").json()) == 3

    pfad = tmp_path / "kunden.json"
    assert pfad.is_file()
    erneut_geladen = KundenRepository(pfad)
    assert erneut_geladen.laden() == 3
    assert erneut_geladen.holen(1003).als_dict() == antwort.json()

    vorher = pfad.read_bytes()
    assert client.post("/kunden", json=NEUER_KUNDE).status_code == 409
    assert pfad.read_bytes() == vorher

@pytest.mark.parametrize(
    "feld, wert",
    [("email", "ungueltig.example.com"), ("geburtsjahr", 1850)],
)
def test_kunde_fachlich_ungueltig(
    client: TestClient, tmp_path: Path, feld: str, wert: str | int
) -> None:
    """Prüft dass ungültige Email Adressen oder Geburtsjahre mit HTTP 422 abgewiesen werden"""
    antwort = client.post("/kunden", json={**NEUER_KUNDE, feld: wert})
    assert antwort.status_code == 422
    assert isinstance(antwort.json()["detail"], str)
    assert not (tmp_path / "kunden.json").exists()
    assert len(client.get("/kunden").json()) == 2

def test_kunde_falsche_form(client: TestClient) -> None:
    """HTTP 422 prüfen bei fehlendem Geburtsjahr oder zu kleiner Kundennummer"""
    ohne_geburtsjahr = NEUER_KUNDE.copy()
    del ohne_geburtsjahr["geburtsjahr"]
    for daten in (ohne_geburtsjahr, {**NEUER_KUNDE, "kundennummer": 12}):
        antwort = client.post("/kunden", json=daten)
        assert antwort.status_code == 422
        assert isinstance(antwort.json()["detail"], list)


def test_bestellung_anlegen_und_abrufen(client: TestClient) -> None:
    """Anlegen und Abrufen der Beispielbestellung mit 79,66€ brutto prüfen"""
    antwort = client.post(
        "/bestellungen", json={"kundennummer": 1002, "positionen": BEISPIELPOSITIONEN}
    )
    assert antwort.status_code == 201
    assert antwort.json() == {
        "bestellnummer": "B-0001",
        "kundennummer": 1002,
        "status": "abgeschlossen",
        "positionen": [
            {
                "artikelnummer": "P-1001",
                "bezeichnung": "Kaffeebohnen 500 g",
                "menge": 3,
                "netto": 26.70,
            },
            {
                "artikelnummer": "P-1002",
                "bezeichnung": "Mineralwasser 12 × 1 l",
                "menge": 6,
                "netto": 45.00,
            },
        ],
        "netto_summe": 71.70,
        "rabatt_betrag": 2.15,
        "mwst_betrag": 10.11,
        "brutto_summe": 79.66,
    }

    gelesen = client.get("/bestellungen/B-0001")
    assert gelesen.status_code == 200
    assert gelesen.json() == antwort.json()
    assert client.get("/bestellungen/B-9999").status_code == 404

@pytest.mark.parametrize(
    "nummer, positionen, status_code",
    [
        (4711, BEISPIELPOSITIONEN, 404),
        (1002, [{"artikelnummer": "P-9999", "menge": 1}], 404),
        (1002, [], 422),
        (1002, [{"artikelnummer": "P-1001", "menge": 0}], 422),
        (12, BEISPIELPOSITIONEN, 422),
    ],
)

def test_bestellung_ungueltig(
    client: TestClient, nummer: int, positionen: list[dict], status_code: int
) -> None:
    """Fehlercodes bei ungültigen Bestelklungen prüfen und dass keine Bestellung entsteht"""
    antwort = client.post(
        "/bestellungen", json={"kundennummer": nummer, "positionen": positionen}
    )
    assert antwort.status_code == status_code
    assert client.get("/bestellungen/B-0001").status_code == 404