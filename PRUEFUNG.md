# Belege lokal prüfen

Lade die [zehn Beispielprojekte](https://github.com/abap-documents/templates/releases/download/v0.5.0/ABAP-Documents-Prozesse-2027.1.zip) herunter. Entpacke die Datei in einen leeren Ordner. Öffne im [Studio](https://abap-documents.github.io/app-document-studio/projects.html) die Projektdatei aus einem der zehn Ordner. Verwende ausschließlich fiktive Daten.

## Welche Prüfung passt?

| Frage | Vorgehen | Aussagegrenze |
| --- | --- | --- |
| Wurde eine exportierte Datei geändert? | Direkt nach der Erzeugung die entpackten Kopien im Studio auswählen. | Der Vergleich gilt für die aktuelle Erzeugung. Ein anderer Zeitstempel im Word-Archiv kann bereits einen Unterschied ergeben. |
| Stimmen die Positionen überein? | Die Rechnungsdateien mit compare.py vergleichen. | Der Vergleich kennt das Tabellenlayout der mitgelieferten Zusammenfassungen. |
| Ist dieselbe Version freigegeben? | Im privaten Teamdienst die Revision öffnen und mit dem Manifest abgleichen. | Im lokalen Entwurf fehlt die Freigabe. Das Manifest trägt keine Signatur. |
| Lassen sich Preisfehler verhindern? | Vor der Freigabe Steuersätze, Zahlungsziel, Rabatte und Beträge mit der Quelle vergleichen. | Eine gemeinsame fehlerhafte Quelle kann in allen Formaten dieselben falschen Werte erzeugen. |

## Fachlicher Vergleich

Installiere Python 3 und Poppler mit dem Programm pdftotext. Wechsle im Terminal in den Ordner mit compare.py. Im folgenden Beispiel liegt der entpackte Ordner INVOICE daneben.

```sh
python3 compare.py INVOICE/EX-INVOICE
```

Der letzte Parameter enthält den gemeinsamen Dateinamen ohne Endung. Das Programm liest XML, PDF, DOCX und HTML. Es schreibt eine JSON-Datei sowie einen HTML-Bericht. Öffne den Bericht im Browser und speichere ihn über den Druckdialog als PDF. Der Rückgabewert ist bei Abweichungen ungleich null. Ein Lesefehler bricht die Prüfung ab. Prüfe nur vertrauenswürdige lokale Beispieldateien.

| Meldung | Bedeutung und Abhilfe |
| --- | --- |
| buyer oder number | Käufername oder Belegnummer fehlt im gelesenen Text. Prüfe Sonderzeichen und Belegzuordnung. |
| total | Der Betrag aus dem XML fehlt in der Zusammenfassung. Vergleiche Währung und Rundung. |
| quantity | Die Menge der angegebenen Position unterscheidet sich. Prüfe Teillieferung und Einheit. |
| missing or changed | Artikel, Reihenfolge oder Positionswert stimmt nicht überein. Vergleiche auch Zeilenumbrüche. |
| HTML cells | Die HTML-Tabelle enthält eine unerwartete Anzahl von Zellen. Prüfe die verwendete Vorlage. |

Die Prüfung ist für die mitgelieferten Belege bestimmt. Eine beliebige Fremdrechnung, die Bankverbindung, Vertragsbedingungen, steuerliche Zulässigkeit und rechtsverbindliche Freigaben bleiben außerhalb des Prüfbereichs.

## Verschiedene Fremdvorlagen vergleichen

Mit Python 3.9 oder neuer vergleicht docdiff.py mindestens zwei Dateien lokal. Nutze einen neuen Ausgabeordner. Die erste Datei dient als Referenz.

```sh
python3 docdiff.py original.docx kopie.pdf export.html --out textvergleich
python3 docdiff.py rechnung.txt daten.xml --profile fields.json --out feldvergleich
python3 docdiff.py scan.png scan.pdf --ocr deu --out scanvergleich
```

Der Textvergleich vereinheitlicht Unicode und Leerraum. Er berücksichtigt die Reihenfolge. Der Feldvergleich verwendet je Feld einen regulären Ausdruck mit einer Klammergruppe. Ein Schlüssel wie `.xml` überschreibt das Standardmuster für eine Dateiendung. Verwende nur geprüfte lokale Profile. Passe fields.json an deine Vorlagen an. Alle Felder sind Pflichtfelder. Wiederholte Positionen werden in ihrer Reihenfolge verglichen. Eindeutige Beträge mit Komma oder Punkt und zwei Nachkommastellen sind im Beispiel vorgesehen. Vermeide Tausendertrennzeichen.

Die Ausgabe enthält report.json und report.html. Der Rückgabewert 0 bedeutet Übereinstimmung der geprüften Inhalte, 1 bedeutet Abweichung oder fehlendes Pflichtfeld und 2 bedeutet Prüffehler. Drucke den HTML-Bericht bei Bedarf als PDF. Berichte enthalten Text aus den Eingabedateien.

| Format | Auswertung |
| --- | --- |
| PDF | Poppler mit pdftotext. Bei OCR zusätzlich pdfinfo und pdftoppm. |
| DOCX, ODT | Textabsätze, bei Word auch Kopf- und Fußzeilen |
| XLSX | Gespeicherte Zellwerte ohne Neuberechnung und Anzeigeformat |
| HTML, XML, SVG | Text beziehungsweise XML-Elementnamen und Textwerte |
| TXT, CSV, MD, JSON, ZPL | UTF-8-Text |
| PNG, JPEG, TIFF, gescannte PDF | Tesseract mit installiertem Sprachpaket. OCR für PDF ist auf 50 Seiten begrenzt. |

OCR kann Zeichen verwechseln. Kontrolliere Zahlen am Original. Die Prüfung deckt keine Unterschriften, eingebetteten Bilder, Formatierung oder beliebige fachliche Regeln ab. Dateien bis 30 MB und Archive bis 80 MB entpackter Größe werden akzeptiert. Nur vertrauenswürdige lokale Dateien verarbeiten.
