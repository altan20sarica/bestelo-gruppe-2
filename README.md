# Bestelo – Gruppe 2

> Allgemeines Shopsystem in Python · Programmieren 2 (BW220) · HWG Ludwigshafen
> Die Aufgabenbeschreibung finden Sie auf OLAT.

Bestelo ist ein Bestellsystem in Python mit Konsolen-Demo und HTTP-API. Es verwaltet verschiedene Kundentypen, berechnet Rabatte und Mehrwertsteuer und wickelt Bestellungen mit Warenkorb und Zahlung ab. In einer eigenen Büro-Demo zeigt Bestelo sechs Artikel für Bürobedarf und Büroausstattung aus einer separaten CSV-Datei.


## Team

| Name | GitHub-Name | Rolle in Phase 2 | Eigene Klassen / Dateien |
|------|-------------|-------|--------------------------|
| Altan Sarica      | @altan20sarica    | 5 · Teamleitung | Web-API, Abhängigkeiten, README, UML und Integration |
| Yakub Karakaya    | @yakubtaha-ai     | 2      | Zahlungsmittel und Bezahlung der Bestellung |
| Mohammadmahdi Zandian | @Mehdixx007   | 3      | Fehlerklassen, Warenkorb und Produkt-Hash |
| Umutcan Yesil     | @Umutcanyesil     | 4      | Repository, Kundendatei, als_dict() und Konsolen-Demo |
| Yunus Apaydin     | @yunus0280        | 1      | Rabattregeln und Einbindung in die Bestellung |


## So starten Sie

Im obersten Projektordner:

```bash
python -m pip install -r requirements.txt # einmalig
python -m pytest               # alle Tests ausführen
python -m bestelo              # Konsolen-Demo starten 
uvicorn bestelo.api:app --reload    #start der API
```

Dann http://127.0.0.1:8000/docs im Browser öffnen.
Server mit STRG + C im Terminal beenden.

## WEB-API

| Methode   | Endpunkt                          | Erfolg    | Fehler    |
|---        |---                                |---        |---        |
| GET       | `/produkte`                       | 200 · Produkte mit Artikelnummer, Bezeichnung, Kategorie, Netto- und Bruttopreis | |
| GET       | `/kunden`                         | 200 · Kundenliste | |
| GET       | `/kunden/{kundennummer}`          | 200 · Kundendaten | 404 · Kunde unbekannt |
| POST      | `/kunden`                         | 201 · Privatkunde angelegt und gespeichert | 409 · Nummer vergeben, 422 · Eingabe ungültig |
| POST      | `/bestellungen`                   | 201 · Bestellung über Warenkorb angelegt und abgeschlossen | 404 · Kunde oder Produkt unbekannt, 422 · Eingabe ungültig |
| GET       | `/bestellungen/{bestellnummer}`   | 200 · Bestellung mit Positionen und Summen | 404 · Bestellung unbekannt |

Die API speichert neue Privatkunden in `bestelo/daten/kunden.json`.

## UML-Klassendiagramm

### Bestelo Gesamtbild

```mermaid
classDiagram
    direction LR

    class api {
        <<Modul>>
        +FastAPI app
    }
    class BaseModel {
        <<Pydantic>>
    }
    class PrivatkundeEingabe {
        +int kundennummer
        +str name
        +str email
        +int geburtsjahr
        +bool stammkunde
    }
    class BestellungEingabe {
        +int kundennummer
        +list~PositionEingabe~ positionen
    }
    class PositionEingabe {
        +str artikelnummer
        +int menge
    }

    class Kunde {
        +int kundennummer
        +str name
        +str email
        +begruessung() str
        +rabattsatz() float
        +als_dict() dict
    }
    class Privatkunde {
        +int geburtsjahr
        +bool stammkunde
        +alter(stichjahr) int
        +rabattsatz() float
        +als_dict() dict
    }
    class Geschaeftskunde {
        +str firmenname
        +str ust_id
        +int zahlungsziel_tage
        +rabattsatz() float
        +als_dict() dict
    }
    class Verein {
        +str registernummer
        +bool gemeinnuetzig
        +rabattsatz() float
        +als_dict() dict
    }
    class Produkt {
        +str artikelnummer
        +str bezeichnung
        +str kategorie
        +float nettopreis
        +float mwst_satz
        +float bruttopreis
        +aus_csv_zeile(zeile) Produkt$
        +aus_csv_datei(pfad) list~Produkt~$
        +__hash__() int
    }
    class Bestellposition {
        +Produkt produkt
        +int menge
        +float netto
        +float mwst
        +float brutto
    }
    class Bestellung {
        +str bestellnummer
        +Kunde kunde
        +str status
        +list~Bestellposition~ positionen
        -Rabattregel _rabattregel
        +int stueckzahl
        +float rabattsatz
        +float netto_summe
        +float rabatt_betrag
        +float netto_nach_rabatt
        +float mwst_betrag
        +float brutto_summe
        +__init__(kunde, rabattregel=None)
        +hinzufuegen(produkt, menge)
        +abschliessen()
        +bezahlen(zahlungsmittel) str
    }
    class Warenkorb {
        +int stueckzahl
        +float netto
        +hinzufuegen(produkt, menge)
        +entfernen(produkt)
        +bestellen(kunde, rabattregel=None) Bestellung
        +__len__() int
        +__contains__(produkt) bool
        +__iter__() Iterator
    }
    class KundenRepository {
        +hinzufuegen(kunde)
        +entfernen(kundennummer)
        +holen(kundennummer) Kunde
        +alle() list~Kunde~
        +naechste_kundennummer() int
        +sichern()
        +laden() int
    }
    class Sortiment {
        +aus_csv(pfad) Sortiment$
        +holen(artikelnummer) Produkt
        +alle() list~Produkt~
    }

    class Rabattregel {
        <<abstract>>
        +rabattsatz(bestellung) float*
        +__str__() str
    }
    class KundenRabatt {
        +rabattsatz(bestellung) float
    }
    class MengenRabatt {
        +int mindest_stueckzahl
        +float satz
        +rabattsatz(bestellung) float
    }
    class BesterRabatt {
        +list~Rabattregel~ regeln
        +rabattsatz(bestellung) float
    }
    class Zahlungsmittel {
        <<Protocol>>
        +gebuehr(betrag) float
        +bezahlen(betrag) str
    }
    class Rechnung {
        +float HOECHSTBETRAG$
        +int zahlungsziel_tage
        +gebuehr(betrag) float
        +bezahlen(betrag) str
    }
    class Kreditkarte {
        +float GEBUEHRENSATZ$
        +str karteninhaber
        +str maskiert
        +gebuehr(betrag) float
        +bezahlen(betrag) str
    }

    api ..> PrivatkundeEingabe
    api ..> BestellungEingabe
    api ..> Warenkorb
    api --> KundenRepository : kunden
    api --> Sortiment : sortiment
    api --> "0..*" Bestellung : bestellungen

    BaseModel <|-- PrivatkundeEingabe
    BaseModel <|-- BestellungEingabe
    BaseModel <|-- PositionEingabe
    BestellungEingabe --> "1..*" PositionEingabe : positionen

    Kunde <|-- Privatkunde
    Kunde <|-- Geschaeftskunde
    Kunde <|-- Verein
    KundenRepository o-- "0..*" Kunde : verwaltet
    Sortiment o-- "0..*" Produkt : verwaltet
    Warenkorb --> "0..*" Produkt : enthaelt
    Warenkorb ..> Bestellung : erzeugt
    Bestellung --> "1" Kunde : kunde
    Bestellung "1" *-- "0..*" Bestellposition : positionen
    Bestellposition --> "1" Produkt : produkt

    Bestellung --> "1" Rabattregel : verwendet
    Rabattregel <|-- KundenRabatt
    Rabattregel <|-- MengenRabatt
    Rabattregel <|-- BesterRabatt
    Rabattregel "1..*" --o BesterRabatt : regeln

    Bestellung ..> Zahlungsmittel : bezahlt mit
    Zahlungsmittel <|.. Rechnung
    Zahlungsmittel <|.. Kreditkarte
```

### Fehlerhierarchie

```mermaid
classDiagram
    direction LR

    Exception <|-- BesteloError
    BesteloError <|-- KundeNichtGefundenError
    BesteloError <|-- KundeExistiertBereitsError
    BesteloError <|-- ProduktNichtGefundenError
    BesteloError <|-- BestellstatusError
    BesteloError <|-- WarenkorbLeerError
    BesteloError <|-- ZahlungAbgelehntError
    BesteloError <|-- DatenfehlerError

    KundeNichtGefundenError : +int kundennummer
    KundeExistiertBereitsError : +int kundennummer
    ProduktNichtGefundenError : +str artikelnummer
    BestellstatusError : +str bestellnummer
    BestellstatusError : +str meldung
```

## Kür – Eigenes Sortiment für Bürobedarf und Büroausstattung

Die Büro-Demo lädt sechs Büroartikel aus `bestelo/daten/sortiment_buero.csv`. Das Sortiment reicht von Druckerpapier und Aktenordnern bis zu Maus und Tastatur. Über `Sortiment.aus_csv()` lädt die Demo die Artikel und zeigt Artikelnummer, Bezeichnung und Bruttopreis an.

Starten Sie die Büro-Demo im Projektordner.

```bash
python -m bestelo.buero_demo
```

Die zugehörigen Tests prüfen das Büro-Sortiment sowie den Import einer separaten Test-CSV.

```bash
python -m pytest tests/test_buero_demo.py
```

## KI-Log

### Eigenes Büro-Sortiment - Kür (ChatGPT)

- Prompt-Idee: Ein Sortiment mit sechs Büroartikeln als CSV anlegen, in einer separaten Konsolen-Demo anzeigen und mit pytest testen
- übernommen: Die Büroartikel-CSV, den Entwurf der Büro-Demo und zwei Tests für die Ausgabe und den CSV-Import
- geändert: Die Demo an `Sortiment.aus_csv()` und die vorhandene Bruttopreisberechnung angebunden. Im zweiten Test den Artikelimport mit einer temporären CSV geprüft