# Kür (KI gestützt)

from pathlib import Path

import pytest

from bestelo import buero_demo


def test_buero_demo_zeigt_die_sechs_bueroartikel(
    capsys: pytest.CaptureFixture[str],
) -> None:
    buero_demo.main()

    zeilen = capsys.readouterr().out.splitlines()
    assert zeilen == [
        "Bestelo – Bürobedarf und Büroausstattung",
        "P-2001 | Druckerpapier A4 (500 Blatt) | 5.95 € brutto",
        "P-2002 | Kugelschreiber blau (10 Stück) | 4.76 € brutto",
        "P-2003 | Aktenordner A4 (80 mm) | 3.57 € brutto",
        "P-2004 | Briefumschläge C5 (25 Stück) | 7.14 € brutto",
        "P-2005 | USB-Maus | 14.28 € brutto",
        "P-2006 | USB-Tastatur | 22.61 € brutto",
    ]


def test_buero_demo_liest_artikel_aus_der_csv(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    csv_datei = tmp_path / "sortiment_buero.csv"
    csv_datei.write_text(
        "artikelnummer;bezeichnung;nettopreis;kategorie\n"
        "P-2999;Test-Notizblock;10.00;Sonstiges\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(buero_demo, "SORTIMENT_PFAD", csv_datei)

    buero_demo.main()

    zeilen = capsys.readouterr().out.splitlines()
    assert zeilen == [
        "Bestelo – Bürobedarf und Büroausstattung",
        "P-2999 | Test-Notizblock | 11.90 € brutto",
    ]