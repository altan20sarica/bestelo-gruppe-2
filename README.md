# Bestelo – Gruppe 2

> Allgemeines Shopsystem in Python · Programmieren 2 (BW220) · HWG Ludwigshafen
> Die Aufgabenbeschreibung finden Sie auf OLAT.

Bestelo ist ein Bestellsystem in Python mit Konsolen-Demo und HTTP-API, welches das Sortiment aus einer CSV-Datei erhält. Die Fachklassen verwalten Privatkunden, Geschäftskunden und Vereine, berechnen Rabatte und Mehrwertsteuer und wickeln Bestellungen mit Warenkorb und Zahlung ab.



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
Server mit STRG + C beenden.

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

```mermaid
classDiagram
    direction TB

    class Kunde {
        +int kundennummer
        +str name
        +str email
        +__init__(kundennummer, name, email)
        +ist_gueltige_email(email) bool$
        +begruessung() str
        +rabattsatz() float
        +__str__() str
        +__repr__() str
        +__eq__(other) bool
    }

    class Privatkunde {
        +int geburtsjahr
        +bool stammkunde
        +__init__(kundennummer, name, email, geburtsjahr, stammkunde)
        +alter(stichjahr) int
        +rabattsatz() float
    }

    class Geschaeftskunde {
        +str firmenname
        +str ust_id
        +int zahlungsziel_tage
        +__init__(kundennummer, name, email, firmenname, ust_id, zahlungsziel_tage)
        +begruessung() str
        +rabattsatz() float
        +__str__() str
    }

    class Verein {
        +str registernummer
        +bool gemeinnuetzig
        +__init__(kundennummer, name, email, registernummer, gemeinnuetzig)
        +begruessung() str
        +rabattsatz() float
    }

    class Produkt {
        +tuple KATEGORIEN$
        +tuple ERMAESSIGTE_KATEGORIEN$
        +float MWST_ERMAESSIGT$
        +float MWST_REGULAER$
        +str artikelnummer
        +str bezeichnung
        +float nettopreis
        +str kategorie
        +float mwst_satz
        +float bruttopreis
        +__init__(artikelnummer, bezeichnung, nettopreis, kategorie)
        +aus_csv_zeile(zeile) Produkt$
        +aus_csv_datei(pfad) list$
        +__str__() str
        +__repr__() str
        +__eq__(other) bool
        +__lt__(other) bool
    }

    class Bestellposition {
        +Produkt produkt
        +int menge
        +float netto
        +float mwst
        +float brutto
        +__init__(produkt, menge)
        +__str__() str
    }

    class Bestellung {
        -int _naechste_nummer$
        +str bestellnummer
        +Kunde kunde
        +str status
        +list positionen
        +float netto_summe
        +float rabatt_betrag
        +float netto_nach_rabatt
        +float mwst_betrag
        +float brutto_summe
        +__init__(kunde, rabattregel=None)
        +hinzufuegen(produkt, menge)
        +abschliessen()
        +__len__() int
        +__str__() str
    }

    Kunde <|-- Privatkunde
    Kunde <|-- Geschaeftskunde
    Kunde <|-- Verein

    Kunde "1" <-- "0..*" Bestellung : kunde
    Produkt "1" <-- "0..*" Bestellposition : produkt
    Bestellung "1" *-- "0..*" Bestellposition : positionen
    Kunde : +als_dict() dict
    Privatkunde : +als_dict() dict
    Geschaeftskunde : +als_dict() dict
    Verein : +als_dict() dict
    Geschaeftskunde : +ist_gueltige_ust_id(ust_id) bool$
    Geschaeftskunde : +ist_gueltiges_zahlungsziel(zahlungsziel) bool$
    Verein : +ist_gueltige_registernummer(registernummer) bool$
    Produkt : +__hash__() int
    Produkt : +aus_csv(pfad) list$
    Bestellung : -Rabattregel _rabattregel
    Bestellung : +int stueckzahl
    Bestellung : +float rabattsatz
    Bestellung : +bezahlen(zahlungsmittel) str
```

### Phase 2 Gesamtbild

```mermaid
classDiagram
    direction LR

    class api {
        <<Modul>>
        +FastAPI app
    }
    class Warenkorb {
        -dict _artikel
        +hinzufuegen(produkt, menge)
        +entfernen(produkt)
        +bestellen(kunde, rabattregel=None) Bestellung
    }
    class Bestellung {
        -Rabattregel _rabattregel
        +int stueckzahl
        +float rabattsatz
        +bezahlen(zahlungsmittel) str
    }
    class Rabattregel {
        <<abstract>>
        +rabattsatz(bestellung) float*
        +__str__() str
    }
    class MengenRabatt {
        +int mindest_stueckzahl
        +float satz
    }
    class BesterRabatt {
        +list~Rabattregel~ regeln
    }
    class Zahlungsmittel {
        <<Protocol>>
        +gebuehr(betrag) float
        +bezahlen(betrag) str
    }
    class Rechnung {
        +int zahlungsziel_tage
    }
    class Kreditkarte {
        +str karteninhaber
        +str maskiert
    }
    class KundenRepository {
        +hinzufuegen(kunde)
        +holen(kundennummer) Kunde
        +alle() list~Kunde~
        +sichern()
        +laden() int
    }
    class Sortiment {
        +holen(artikelnummer) Produkt
        +alle() list~Produkt~
    }

    api ..> Warenkorb
    api --> KundenRepository : kunden
    api --> Sortiment : sortiment

    Warenkorb ..> Bestellung : erzeugt
    Warenkorb --> "0..*" Produkt : enthaelt
    Bestellung --> "1" Kunde : kunde
    Bestellung --> "1" Rabattregel : verwendet
    Bestellung ..> Zahlungsmittel : bezahlen()

    Rabattregel <|-- KundenRabatt
    Rabattregel <|-- MengenRabatt
    Rabattregel <|-- BesterRabatt
    BesterRabatt o-- "1..*" Rabattregel : regeln

    Zahlungsmittel <|.. Rechnung
    Zahlungsmittel <|.. Kreditkarte

    KundenRepository o-- "0..*" Kunde : verwaltet
    Sortiment o-- "0..*" Produkt : verwaltet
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

## Ideen für Phase 2

- Branche: Bürobedarf und Büroausstattung
- Features: - Filter nach Kategorie und Preis 
            - ### Lagerbestand anzeigen und bei einer Bestellung aktualisieren ###
            - Bestellbestätigung ausgeben

## KI- Log
