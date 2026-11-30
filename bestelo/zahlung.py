"""Zahlungsmittel für Bestelo (Abschnitt 5.2).

Enthält das Protocol Zahlungsmittel sowie die Klassen Rechnung und Kreditkarte.
"""

from typing import Protocol

from bestelo.fehler import ZahlungAbgelehntError


class Zahlungsmittel(Protocol):
    """Schnittstelle für Zahlungsmittel."""

    def gebuehr(self, betrag: float) -> float:
        """Berechnet die Gebühr für den angegebenen Betrag."""
        ...

    def bezahlen(self, betrag: float) -> str:
        """Führt die Zahlung aus und gibt den Belegtext zurück."""
        ...


class Rechnung(Zahlungsmittel):
    """Zahlung auf Rechnung mit Zahlungsziel und Höchstbetrag."""

    HOECHSTBETRAG = 5000.00

    def __init__(self, zahlungsziel_tage: int = 14) -> None:
        self.zahlungsziel_tage = zahlungsziel_tage

    @property
    def zahlungsziel_tage(self) -> int:
        return self._zahlungsziel_tage

    @zahlungsziel_tage.setter
    def zahlungsziel_tage(self, wert: int) -> None:
        if not isinstance(wert, int) or wert < 1 or wert > 60:
            raise ValueError("Zahlungsziel muss zwischen 0 und 60 Tagen liegen.")
        self._zahlungsziel_tage = wert

    def gebuehr(self, betrag: float) -> float:
        return 0.0

    def bezahlen(self, betrag: float) -> str:
        if betrag >= self.HOECHSTBETRAG:
            raise ValueError(
                f"Rechnungsbetrag {betrag:.2f} € übersteigt Höchstbetrag von "
                f"{self.HOECHSTBETRAG:.2f} €"
            )
        return (
            f"Rechnung über {betrag:.2f} €, "
            f"zahlbar innerhalb von {self.zahlungsziel_tage} Tagen"
        )


class Kreditkarte(Zahlungsmittel):
    """Zahlung per Kreditkarte mit 1,5 % Gebühr."""

    GEBUEHRENSATZ = 0.015

    def __init__(self, karteninhaber: str, nummer: str) -> None:
        if not isinstance(karteninhaber, str) or not karteninhaber.strip():
            raise ValueError("Karteninhaber darf nicht leer sein.")
        if not isinstance(nummer, str):
            raise ValueError("Kartennummer muss eine Zeichenkette sein.")

        bereinigt = nummer.strip()
        if len(bereinigt) != 16 or not bereinigt.isdigit():
            raise ValueError("Kartennummer muss aus genau 16 Ziffern bestehen.")

        self._karteninhaber = karteninhaber.strip()
        self._nummer = bereinigt

    @property
    def karteninhaber(self) -> str:
        return self._karteninhaber

    def maskiert(self) -> str:
        return f"****{self._nummer[-4:]}"

    def gebuehr(self, betrag: float) -> float:
        return betrag * self.GEBUEHRENSATZ

    def bezahlen(self, betrag: float) -> str:
        return f"Kreditkarte {self.maskiert()}: {betrag:.2f} € belastet"
