import pytest

from bestelo.__main__ import CSV_PFAD, main

def test_demo_phase2(capsys: pytest.CaptureFixture[str]) -> None:
    """Demo Ausgabe zu Rechnung, Kartenzahlung, Kundenspeicjerung"""
    echte_kundendatei = CSV_PFAD.with_name("kunden.json")
    vorher = echte_kundendatei.read_bytes()
    
    main()
    ausgabe = capsys.readouterr().out
    
    assert "Rechnung über 79.66 €, zahlbar innerhalb von 30 Tagen" in ausgabe
    assert "102.82 €" in ausgabe
    assert "Kreditkarte **** 4242: 104.36 € belastet" in ausgabe
    assert "3 Kunden gespeichert und wieder geladen" in ausgabe
    assert echte_kundendatei.read_bytes() == vorher