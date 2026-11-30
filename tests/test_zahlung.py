"""Tests für Zahlungsmittel und Bestellung.bezahlen() (Abschnitt 5.2)."""

import pytest

from bestelo.bestellungen import Bestellung
from bestelo.fehler import BestellstatusError, ZahlungAbgelehntError
from bestelo.kunden import Privatkunde
from bestelo.produkte import Produkt
from bestelo.zahlung import Kreditkarte, Rechnung, Zahlungsmittel


def test_protocol_ohne_vererbung() -> None:
    """Rechnung und Kreditkarte erfüllen das Protocol Zahlungsmittel ohne Vererbung."""
    rechnung = Rechnung()
    karte = Kreditkarte("Anna Müller", "4111 1111 1111 4242")

    assert isinstance(rechnung, Zahlungsmittel)
    assert isinstance(karte, Zahlungsmittel)
    assert Zahlungsmittel not in Rechnung.__mro__
    assert Zahlungsmittel not in Kreditkarte.__mro__


def test_rechnung_beleg_und_hoechstbetrag() -> None:
    """Rechnung liefert exakten Belegtext und lehnt Beträge über 5000.00 € ab."""
    rechnung = Rechnung(zahlungsziel_tage=30)
    assert rechnung.gebuehr(79.66) == 0.0
    assert (
        rechnung.bezahlen(79.66)
        == "Rechnung über 79.66 €, zahlbar innerhalb von 30 Tagen"
    )
    assert (
        Rechnung().bezahlen(5000.00)
        == "Rechnung über 5000.00 €, zahlbar innerhalb von 14 Tagen"
    )

    with pytest.raises(ZahlungAbgelehntError):
        rechnung.bezahlen(5000.01)


@pytest.mark.parametrize("tage", [-1, 61, True])
def test_rechnung_ungueltiges_zahlungsziel(tage: int) -> None:
    """Ungültige Zahlungsziele werfen einen ValueError."""
    with pytest.raises(ValueError):
        Rechnung(zahlungsziel_tage=tage)


def test_kreditkarte_gebuehr_maskiert_und_beleg() -> None:
    """Kreditkarte berechnet 1,5 % Gebühr, maskiert die Nummer und liefert den Beleg."""
    karte = Kreditkarte("Anna Müller", "4111 1111 1111 4242")

    assert karte.maskiert == "**** 4242"
    assert karte.gebuehr(102.82) == 1.54
    assert karte.bezahlen(102.82) == "Kreditkarte **** 4242: 104.36 € belastet"


@pytest.mark.parametrize(
    "nummer",
    [
        "4111 1111 1111 424",
        "4111 1111 1111 42421",
        "4111 1111 1111 424A",
        "",
    ],
)
def test_kreditkarte_ungueltige_nummer(nummer: str) -> None:
    """Kartennummern mit falscher Länge oder Nicht-Ziffern werfen ValueError."""
    with pytest.raises(ValueError):
        Kreditkarte("Anna Müller", nummer)


def test_bestellung_bezahlen_statusuebergaenge() -> None:
    """Nur abgeschlossene Bestellungen sind bezahlbar; doppeltes Bezahlen scheitert."""
    anna = Privatkunde(1001, "Anna Müller", "anna@example.com", 1995)
    fachbuch = Produkt("P-1004", "Fachbuch Python-Grundlagen", 24.90, "Bücher")
    bestellung = Bestellung(anna)
    bestellung.hinzufuegen(fachbuch)

    with pytest.raises(BestellstatusError):
        bestellung.bezahlen(Rechnung())

    bestellung.abschliessen()
    beleg = bestellung.bezahlen(Rechnung())

    assert beleg == "Rechnung über 26.64 €, zahlbar innerhalb von 14 Tagen"
    assert bestellung.status == "bezahlt"

    with pytest.raises(BestellstatusError):
        bestellung.bezahlen(Rechnung())


def test_abgelehnte_zahlung_laesst_status_abgeschlossen() -> None:
    """Bei abgelehnter Zahlung bleibt der Status abgeschlossen und ein neuer Versuch klappt."""
    anna = Privatkunde(1001, "Anna Müller", "anna@example.com", 1995)
    fachbuch = Produkt("P-1004", "Fachbuch Python-Grundlagen", 24.90, "Bücher")
    bestellung = Bestellung(anna)
    bestellung.hinzufuegen(fachbuch, 200)
    bestellung.abschliessen()

    with pytest.raises(ZahlungAbgelehntError):
        bestellung.bezahlen(Rechnung())

    assert bestellung.status == "abgeschlossen"

    karte = Kreditkarte("Anna Müller", "4111 1111 1111 4242")
    beleg = bestellung.bezahlen(karte)
    assert bestellung.status == "bezahlt"
    assert beleg.startswith("Kreditkarte **** 4242: ")
