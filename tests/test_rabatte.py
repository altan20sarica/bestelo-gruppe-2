"""Tests für die Rabattregeln → Person 1 (Abschnitt 5.1)"""

import pytest

from bestelo.rabatte import Rabattregel, KundenRabatt, MengenRabatt, BesterRabatt
from bestelo.kunden import Privatkunde
from bestelo.produkte import Produkt
from bestelo.bestellungen import Bestellung


def _anna() -> Privatkunde:
    """Anna Müller: Privatkundin, Stammkundin → 2 %."""
    return Privatkunde(1001, "Anna Müller", "anna@example.com", 1990, stammkunde=True)


def _wasser() -> Produkt:
    """Mineralwasser: 7,50 € netto, Getränke, 19 %."""
    return Produkt("P-100001", "Mineralwasser", 7.50, "Getränke")


def test_rabattregel_ist_abstrakt():
    """Die ABC lässt sich nicht direkt instanziieren."""
    with pytest.raises(TypeError):
        Rabattregel()


def test_kundenrabatt_delegiert_an_kunde():
    """KundenRabatt gibt den Satz des Kunden zurück (hier 2 %)."""
    bestellung = Bestellung(_anna())
    assert KundenRabatt().rabattsatz(bestellung) == 0.02


def test_mengenrabatt_schwelle():
    """MengenRabatt: unter 10 Stück 0 %, ab 10 Stück 4 %."""
    bestellung = Bestellung(_anna())
    regel = MengenRabatt()

    bestellung.hinzufuegen(_wasser(), 9)
    assert bestellung.stueckzahl == 9
    assert regel.rabattsatz(bestellung) == 0.0

    bestellung.hinzufuegen(_wasser(), 1)  # jetzt 10
    assert bestellung.stueckzahl == 10
    assert regel.rabattsatz(bestellung) == 0.04


def test_bester_rabatt_nimmt_hoechsten_satz():
    """BesterRabatt: 4 % (Menge) schlägt 2 % (Kunde) – nicht addiert."""
    bestellung = Bestellung(_anna())
    bestellung.hinzufuegen(_wasser(), 12)
    regel = BesterRabatt(KundenRabatt(), MengenRabatt())
    assert regel.rabattsatz(bestellung) == 0.04


def test_anna_rechenbeispiel():
    """Anna-Beispiel aus der Aufgabe: 12 × 7,50 € → 102,82 € brutto."""
    bestellung = Bestellung(_anna(), rabattregel=BesterRabatt(KundenRabatt(), MengenRabatt()))
    bestellung.hinzufuegen(_wasser(), 12)

    assert bestellung.netto_summe == 90.00
    assert bestellung.rabattsatz == 0.04
    assert bestellung.rabatt_betrag == 3.60
    assert bestellung.netto_nach_rabatt == 86.40
    assert bestellung.mwst_betrag == 16.42
    assert bestellung.brutto_summe == 102.82