@echo off
title Schulcloud-Mailchecker installieren

echo.
echo ============================================
echo Schulcloud-Mailchecker - Installation
echo ============================================
echo.
echo Dieses Installationsprogramm richtet die benoetigten
echo Komponenten fuer den Schulcloud-Mailchecker ein.
echo.

echo Pruefe Python-Installation...
python --version >nul 2>&1

if errorlevel 1 (
    echo.
    echo FEHLER: Python wurde auf diesem Computer nicht gefunden.
    echo.
    echo Bitte installieren Sie zuerst Python von:
    echo https://www.python.org/downloads/
    echo.
    echo WICHTIG:
    echo Beim Installieren muss der Haken gesetzt werden bei:
    echo "Add Python to PATH"
    echo.
    echo Danach kann diese Installation erneut gestartet werden.
    echo.
    pause
    exit /b 1
)

echo Python wurde gefunden.
echo.

echo Aktualisiere pip...
python -m pip install --upgrade pip

if errorlevel 1 (
    echo.
    echo WARNUNG: pip konnte nicht aktualisiert werden.
    echo Die Installation wird trotzdem fortgesetzt.
    echo.
)

echo.
echo Installiere benoetigte Python-Pakete...
python -m pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo FEHLER: Die benoetigten Python-Pakete konnten nicht installiert werden.
    echo.
    echo Bitte pruefen Sie die Internetverbindung und starten Sie die Installation erneut.
    echo.
    pause
    exit /b 1
)

echo.
echo Installiere Playwright-Browser Chromium...
python -m playwright install chromium

if errorlevel 1 (
    echo.
    echo FEHLER: Der Playwright-Browser konnte nicht installiert werden.
    echo.
    echo Bitte pruefen Sie die Internetverbindung und starten Sie die Installation erneut.
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================
echo Installation abgeschlossen.
echo ============================================
echo.
echo Der Schulcloud-Mailchecker wurde vorbereitet.
echo Der Einrichtungsassistent wird nun automatisch gestartet.
echo.

exit /b 0