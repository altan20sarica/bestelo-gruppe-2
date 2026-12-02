from bestelo.kunden import Kunde, Privatkunde, Geschaeftskunde, Verein
anna = Privatkunde(1001, "Anna Müller", "anna@example.com", 1995, stammkunde=True)
ben = Geschaeftskunde(1002, "Ben Schmidt", "ben@schmidt-it.de",
                      "Schmidt IT GmbH", "DE123456789", zahlungsziel_tage=30)
print(anna.als_dict())
print(ben.als_dict())
