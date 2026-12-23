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
