# Schulcloud-Mailchecker für Thüringen

**Kostenloses Hilfstool für Lehrkräfte zur automatischen Benachrichtigung bei neuen Schulcloud-Mails**

© Torsten Montag, Dipl. Betriebswirt, Regelschullehrer  
https://www.torstenmontag.de
https://www.linkedin.com/in/torsten-montag-006262215/

---

## Beschreibung

Der **Schulcloud-Mailchecker** ist ein inoffizielles Windows-Hilfstool für Lehrkräfte und andere Nutzerinnen und Nutzer der Schulcloud.

Das Programm prüft automatisch, ob neue ungelesene Schulcloud-Mails vorhanden sind.  
Wenn neue Mails gefunden werden, wird eine Telegram-Benachrichtigung mit **Absender und Betreff** gesendet.

Das Ziel ist, den schulischen Alltag zu erleichtern, wenn keine offizielle Push-Benachrichtigung, App, IMAP-Schnittstelle oder automatische Mailweiterleitung zur Verfügung steht.

---

## Funktionen

- automatischer Login über die normale Schulcloud-Weboberfläche
- Prüfung auf ungelesene Mails
- Telegram-Benachrichtigung bei neuen Mails
- Anzeige von Absender und Betreff in der Telegram-Nachricht
- Einrichtungsassistent für Schulcloud- und Telegram-Daten
- automatische Ermittlung der Telegram Chat-ID
- Testnachricht per Telegram
- automatische Prüfung nach Windows-Anmeldung
- ca. 5 Minuten Verzögerung nach Windows-Start
- maximal eine Prüfung pro Tag
- lokale Speicherung der Konfiguration
- kostenlos nutzbar und frei weitergebbar

---

## Datenschutz & Zugangsdaten

Die Schulcloud-Zugangsdaten werden ausschließlich lokal auf dem eigenen Windows-PC gespeichert.

Die Zugangsdaten werden in der Datei `config.json` im Programmordner gespeichert.

Das Programm enthält keine Funktion, die Schulcloud-Zugangsdaten an Torsten Montag, eine zentrale Datenbank oder einen fremden Server überträgt.

Die Zugangsdaten werden nur verwendet, um sich automatisch über die normale Schulcloud-Weboberfläche anzumelden und nach ungelesenen Mails zu suchen.

Wichtig:  
Für den Login werden die Zugangsdaten technisch an die Schulcloud-Anmeldeseite übermittelt – genau wie bei einer normalen manuellen Anmeldung im Browser.

---

## Hinweis zu Telegram

Telegram wird ausschließlich für die Benachrichtigung verwendet.

Es werden keine vollständigen Mailinhalte per Telegram versendet.

Die Telegram-Benachrichtigung enthält nur:

- Anzahl neuer ungelesener Mails
- Absender
- Betreff

Antworten auf Schulmails erfolgen weiterhin im offiziellen Schulcloud-Postfach.

---

## Was das Programm nicht macht

Das Programm:

- leitet keine vollständigen Mails weiter
- beantwortet keine Mails
- löscht keine Mails
- verändert keine Mails
- speichert keine Daten auf einem externen Server
- verwendet kein Tracking
- überträgt keine Schulcloud-Zugangsdaten an den Herausgeber
- ist kein offizielles Produkt der Schulcloud, des Schulportals, eines Ministeriums oder eines Schulträgers

---

## Installation für normale Nutzer

Für normale Nutzerinnen und Nutzer wird empfohlen, die fertige Setup-Datei aus dem Bereich **Releases** zu verwenden.

1. Setup-Datei herunterladen
2. Setup-Datei starten
3. Installation durchführen
4. Einrichtungsassistent ausfüllen
5. Telegram-Testnachricht senden
6. automatische Prüfung einrichten

Download:

Siehe Bereich **Releases** dieses GitHub-Projekts.

---

## Portable ZIP-Version

Alternativ kann die ZIP-Version genutzt werden.

Dafür:

1. ZIP-Datei vollständig entpacken
2. `install.bat` starten
3. `start_setup.bat` starten
4. Einrichtungsassistent ausfüllen

Wichtig:  
Das Programm sollte nicht direkt aus der ZIP-Datei gestartet werden.  
Der Ordner muss vorher entpackt werden.

---

## Voraussetzungen

Für die Skript-/ZIP-Version wird benötigt:

- Windows
- Python
- Internetverbindung
- Telegram
- Schulcloud-Zugangsdaten

Die Installation richtet die benötigten Python-Pakete automatisch ein:

- `playwright`
- `requests`

Außerdem wird der Playwright-Browser Chromium installiert.

---

## Projektstruktur

```text
schulcloud-mailchecker/
│
├── config_gui.py
├── main.py
├── install.bat
├── start_setup.bat
├── requirements.txt
├── README.txt
├── README.md
├── LICENSE
└── .gitignore
