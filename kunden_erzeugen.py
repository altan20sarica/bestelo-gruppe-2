from bestelo.repository import KundenRepository
from bestelo.kunden import Privatkunde, Geschaeftskunde, Verein

repo = KundenRepository("bestelo/daten/kunden.json")
repo.hinzufuegen(Privatkunde(1001, "Anna Müller", "anna@example.com", 1995, stammkunde=True))
repo.hinzufuegen(Geschaeftskunde(1002, "Ben Schmidt", "ben@schmidt-it.de", "Schmidt IT GmbH", "DE123456789", zahlungsziel_tage=30))
repo.hinzufuegen(Verein(1003, "SV Musterstadt", "info@sv-musterstadt.de", "VR 12345", gemeinnuetzig=True))
repo.sichern()
