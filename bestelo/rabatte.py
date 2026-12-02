"""Rabattregeln für Bestelo.

Klasse Rabattregel (ABC) und drei Strategien → Person 1 (Abschnitt 5.1)
"""

from abc import ABC, abstractmethod


class Rabattregel(ABC):
    """Abstrakte Basisklasse für alle Rabattregeln."""

    @abstractmethod
    def rabattsatz(self, bestellung) -> float:
        """Gibt den Rabattsatz (0.0 bis 1.0) für die Bestellung zurück."""
        ...

    def __str__(self) -> str:
        """Lesbare Darstellung der Regel."""
        return type(self).__name__


class KundenRabatt(Rabattregel):
    """Rabatt nach Kundentyp (Standard aus Phase 1: 0 % / 2 % / 3 % / 5 %)."""

    def rabattsatz(self, bestellung) -> float:
        """Delegiert an den Rabattsatz des Kunden der Bestellung."""
        return bestellung.kunde.rabattsatz()


class MengenRabatt(Rabattregel):
    """Rabatt ab einer Mindest-Stückzahl über alle Positionen."""

    def __init__(self, mindest_stueckzahl: int = 10, satz: float = 0.04) -> None:
        """Setzt Mindest-Stückzahl (Standard 10) und Rabattsatz (Standard 4 %)."""
        if mindest_stueckzahl < 1:
            raise ValueError("Mindest-Stückzahl muss mindestens 1 sein")
        if not 0.0 <= satz <= 1.0:
            raise ValueError("Rabattsatz muss zwischen 0 und 1 liegen")
        self._mindest_stueckzahl = mindest_stueckzahl
        self._satz = satz

    @property
    def mindest_stueckzahl(self) -> int:
        """Gibt die Mindest-Stückzahl zurück."""
        return self._mindest_stueckzahl

    @property
    def satz(self) -> float:
        """Gibt den Rabattsatz zurück."""
        return self._satz

    def rabattsatz(self, bestellung) -> float:
        """Gibt den Satz zurück, wenn die Gesamtstückzahl die Schwelle erreicht, sonst 0."""
        if bestellung.stueckzahl >= self._mindest_stueckzahl:
            return self._satz
        return 0.0


class BesterRabatt(Rabattregel):
    """Kombiniert mehrere Regeln – es gilt der höchste Rabattsatz (nicht addiert)."""

    def __init__(self, *regeln: Rabattregel) -> None:
        """Nimmt beliebig viele Rabattregeln entgegen."""
        if not regeln:
            raise ValueError("BesterRabatt braucht mindestens eine Regel")
        self._regeln = list(regeln)

    @property
    def regeln(self) -> list:
        """Gibt eine Kopie der enthaltenen Regeln zurück."""
        return list(self._regeln)

    def rabattsatz(self, bestellung) -> float:
        """Gibt den höchsten Rabattsatz aller enthaltenen Regeln zurück."""
        return max(regel.rabattsatz(bestellung) for regel in self._regeln)

    def __str__(self) -> str:
        """Lesbare Darstellung inkl. der enthaltenen Regeln."""
        innen = ", ".join(str(r) for r in self._regeln)
        return f"BesterRabatt({innen})"