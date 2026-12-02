import pytest
from bestelo.repository import KundenRepository
from bestelo.kunden import Privatkunde
from bestelo.fehler import KundeNichtGefundenError, KundeExistiertBereitsError

def test_holen() -> None:
    repo = KundenRepository("test.json")
    with pytest.raises(KundeNichtGefundenError):
        repo.holen(4711)

def test_sichern(tmp_path) -> None:
    pfad = tmp_path/"kunden.json"
    repo = KundenRepository(pfad)
    anna = Privatkunde(1001, "Anna Müller", "anna@example.com", 1995)
    repo.hinzufuegen(anna)
    repo.sichern()

    neu = KundenRepository(pfad)
    assert neu.laden() == 1  
    assert neu.holen(1001).name == "Anna Müller" 

def test_doppelter_kunde(tmp_path) ->None:
    pfad = tmp_path / "kunde.json"
    repo = KundenRepository(pfad)
    anna = Privatkunde(1001, "Anna Müller", "anna@example.com", 1995)
    repo.hinzufuegen(anna)
    with pytest.raises(KundeExistiertBereitsError):
        KundenRepository.hinzufuegen(anna)

