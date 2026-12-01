from bestelo.repository import KundenRepository
from bestelo.kunden import Privatkunde, Geschaeftskunde, Verein

repo = KundenRepository ("bestelo.repository/daten/produkt.json")
repo.hinzufuegen(1001, "Anna Müller", "anna@example.com", 1995, stammkunde=true)
repo.hinzufuegen(1002, "Ben Schmidt", "ben@schmidt-it.de", "Schmidt IT GmbH", "zahlungsziel_tage=30", "DE123456789")
repo.hinzufuegen(1003,)
repo.sichern()