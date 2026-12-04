
from pathlib import Path
import sys

text = Path(sys.argv[1]).read_text(encoding="utf-8")

schritte = 0
for zeile in text.splitlines():
    if zeile.startswith(("1.", "2.", "3.", "4.")):
        schritte += 1

letzte_zeile = text.strip().splitlines()[-1]

print("Gramm statt Löffel:", " g" in text and "Löffel" not in text)
print("Genau drei Schritte:", schritte == 3)
print("Temperatur mit Toleranz:", "°C ±" in text)
print("Fehlersatz am Ende:", letzte_zeile.startswith("Häufigster Fehler:"))
