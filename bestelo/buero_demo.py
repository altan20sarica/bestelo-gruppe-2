# Kür (KI gestützt)

"""Konsolen-Demo für das Bürobedarf-Sortiment."""

from pathlib import Path

from bestelo.repository import Sortiment


SORTIMENT_PFAD = Path(__file__).resolve().parent / "daten" / "sortiment_buero.csv"


def main() -> None:
    """Lädt die Büroartikel und gibt sie mit Bruttopreis aus."""
    sortiment = Sortiment.aus_csv(SORTIMENT_PFAD)
    print("Bestelo – Bürobedarf und Büroausstattung")
    for produkt in sortiment.alle():
        print(
            f"{produkt.artikelnummer} | {produkt.bezeichnung} | "
            f"{produkt.bruttopreis:.2f} € brutto"
        )


if __name__ == "__main__":
    main()