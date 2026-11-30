"""Zahlungsmittel für Bestelo (Abschnitt 5.2).

Enthält das Protocol Zahlungsmittel sowie die Klassen Rechnung und Kreditkarte.
"""

from typing import Protocol, runtime_checkable

from bestelo.fehler import ZahlungAbgelehntError


@runtime_checkable
class Zahlungsmittel(Protocol):
    """Schnittstelle für Zahlungsmittel ohne Vererbung (Duck Typing)."""

    def gebuehr(self, betrag: float) -> float:
        """Berechnet die Gebühr für den angegebenen Betrag."""
        ...

    def bezahlen(self, betrag: float) -> str:
        """Führt die Zahlung aus und gibt den Belegtext zurück."""
        ...


class Rechnung:
    """Zahlung auf Rechnung mit Zahlungsziel und Höchstbetrag."""

    HOECHSTBETRAG = 5000.00

    def __init__(self, zahlungsziel_tage: int = 14) -> None:
        """Erstellt ein Rechnungs-Zahlungsmittel mit Zahlungsziel 0 bis 60 Tage."""
        self.zahlungsziel_tage = zahlungsziel_tage

    @property
    def zahlungsziel_tage(self) -> int:
        """Gibt das Zahlungsziel in Tagen zurück."""
        return self._zahlungsziel_tage

    @zahlungsziel_tage.setter
    def zahlungsziel_tage(self, wert: int) -> None:
        """Setzt das Zahlungsziel (0–60 Tage), sonst ValueError."""
        if type(wert) is not int or not (0 <= wert <= 60):
            raise ValueError("Zahlungsziel muss zwischen 0 und 60 Tagen liegen.")
        self._zahlungsziel_tage = wert

    def gebuehr(self, betrag: float) -> float:
        """Für Rechnungen fällt keine Gebühr an."""
        return 0.0

    def bezahlen(self, betrag: float) -> str:
        """Prüft den Höchstbetrag und liefert den Rechnungsbeleg."""
        if betrag > self.HOECHSTBETRAG:
            raise ZahlungAbgelehntError(
                f"Rechnungsbetrag {betrag:.2f} € übersteigt Höchstbetrag von "
                f"{self.HOECHSTBETRAG:.2f} €"
            )
        return (
            f"Rechnung über {betrag:.2f} €, "
            f"zahlbar innerhalb von {self.zahlungsziel_tage} Tagen"
        )


class Kreditkarte:
    """Zahlung per Kreditkarte mit 1,5 % Gebühr."""

    GEBUEHRENSATZ = 0.015

    def __init__(self, karteninhaber: str, nummer: str) -> None:
        """Erstellt eine Kreditkarte und prüft Inhaber sowie 16-stellige Nummer."""
        if not isinstance(karteninhaber, str) or not karteninhaber.strip():
            raise ValueError("Karteninhaber darf nicht leer sein.")
        if not isinstance(nummer, str):
            raise ValueError("Kartennummer muss eine Zeichenkette sein.")

        bereinigt = nummer.replace(" ", "")
        if len(bereinigt) != 16 or not (bereinigt.isascii() and bereinigt.isdigit()):
            raise ValueError("Kartennummer muss aus genau 16 Ziffern bestehen.")

        self._karteninhaber = karteninhaber.strip()
        self._nummer = bereinigt

    @property
    def karteninhaber(self) -> str:
        """Gibt den Namen des Karteninhabers zurück."""
        return self._karteninhaber

    @property
    def maskiert(self) -> str:
        """Gibt die maskierte Kartennummer zurück (nur die letzten 4 Ziffern)."""
        return f"**** {self._nummer[-4:]}"

    def gebuehr(self, betrag: float) -> float:
        """Berechnet die Kreditkartengebühr von 1,5 %, auf 2 Nachkommastellen gerundet."""
        return round(betrag * self.GEBUEHRENSATZ, 2)

    def bezahlen(self, betrag: float) -> str:
        """Berechnet Gesamtbetrag inkl. Gebühr und liefert den Belastungsbeleg."""
        gesamtbetrag = round(betrag + self.gebuehr(betrag), 2)
        return f"Kreditkarte {self.maskiert}: {gesamtbetrag:.2f} € belastet"
