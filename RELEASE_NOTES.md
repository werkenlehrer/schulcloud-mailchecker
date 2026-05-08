# Release Notes – Schulcloud-Mailchecker v1.0

## Version 1.0

Erstveröffentlichung des Schulcloud-Mailcheckers.

Der Schulcloud-Mailchecker ist ein kostenloses, inoffizielles Windows-Hilfstool für Lehrkräfte und andere Nutzerinnen und Nutzer der Schulcloud.

Das Programm prüft automatisch, ob neue ungelesene Schulcloud-Mails vorhanden sind, und sendet bei neuen Nachrichten eine Telegram-Benachrichtigung mit Absender und Betreff.

---

## Enthaltene Funktionen

- automatischer Login über die normale Schulcloud-Weboberfläche
- Prüfung auf ungelesene Mails
- Telegram-Benachrichtigung bei neuen ungelesenen Mails
- Anzeige von Absender und Betreff in der Telegram-Nachricht
- grafischer Einrichtungsassistent
- Eingabe der Schulcloud-Zugangsdaten
- Eingabe des Telegram Bot Tokens
- automatische Ermittlung der Telegram Chat-ID
- Testnachricht per Telegram
- Passwort-anzeigen-Funktion im Einrichtungsassistenten
- Datenschutz-Hinweise direkt im Einrichtungsassistenten
- automatische Prüfung nach Windows-Anmeldung
- ca. 5 Minuten Verzögerung nach Windows-Anmeldung
- maximal eine automatische Prüfung pro Tag
- Möglichkeit zum manuellen Testlauf
- Möglichkeit zum Löschen der automatischen Prüfung
- lokale Speicherung der Konfiguration
- offene Python-Dateien zur Transparenz
- README mit Installations- und Datenschutzhinweisen
- MIT-Lizenz

---

## Datenschutz

Die Schulcloud-Zugangsdaten werden ausschließlich lokal auf dem eigenen Windows-PC gespeichert.

Das Programm enthält keine Funktion, die Schulcloud-Zugangsdaten an den Herausgeber, eine zentrale Datenbank oder einen fremden Server überträgt.

Für den Login werden die Zugangsdaten technisch an die Schulcloud-Anmeldeseite übermittelt – genau wie bei einer normalen manuellen Anmeldung im Browser.

Per Telegram werden keine vollständigen Mailinhalte versendet.

Die Telegram-Benachrichtigung enthält nur:

- Anzahl neuer ungelesener Mails
- Absender
- Betreff

---

## Bekannte Einschränkungen

- Das Programm ist abhängig von der aktuellen Schulcloud-Weboberfläche.
- Änderungen am Login-Verfahren oder an der Mailoberfläche können Anpassungen am Programm erforderlich machen.
- Das Programm ist kein offizielles Produkt der Schulcloud, des Schulportals, eines Ministeriums oder eines Schulträgers.
- Der Mailchecker kann nur prüfen, wenn der Windows-PC eingeschaltet ist und eine Windows-Anmeldung erfolgt ist.
- Für die Benachrichtigung wird ein eigener Telegram-Bot benötigt.
- Die Einrichtung setzt voraus, dass Python auf dem Windows-PC vorhanden ist oder nachinstalliert wird.

---

## Nicht enthalten

Das Programm:

- leitet keine vollständigen Mails weiter
- beantwortet keine Mails
- löscht keine Mails
- verändert keine Mails
- speichert keine Daten auf einem externen Server
- verwendet kein Tracking

---

## Weitergabe

Das Programm darf kostenlos genutzt, kopiert, verändert und weitergegeben werden.

Die persönliche Datei `config.json` darf nicht weitergegeben werden, wenn dort bereits eigene Zugangsdaten gespeichert wurden.

---

## Herausgeber

Torsten Montag, Dipl. Betriebswirt, DigitalExperte, KI-Programmierer, Regelschullehrer  
https://www.torstenmontag.de
https://www.linkedin.com/in/torsten-montag-006262215/
