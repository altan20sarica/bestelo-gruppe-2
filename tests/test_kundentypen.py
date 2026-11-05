from bestelo.kunden import Geschaeftskunde, Kunde, Privatkunde, Verein

ben = Geschaeftskunde(1002, "Ben Schmidt", "ben@schmidt-it.de",
                    "Schmidt IT GmbH", "de 123 456 789")
print(ben)
print(ben.ust_id, ben.zahlungsziel_tage, ben.rabattsatz())
print(ben.begruessung())
try:
    ben.zahlungsziel_tage = 90
except ValueError as fehler:
    print("Fehler:", fehler)