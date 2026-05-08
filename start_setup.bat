@echo off
title Schulcloud-Mailchecker einrichten

echo.
echo ============================================
echo Schulcloud-Mailchecker - Einrichtung
echo ============================================
echo.
echo Der Einrichtungsassistent wird gestartet.
echo.

python config_gui.py

if errorlevel 1 (
    echo.
    echo FEHLER: Der Einrichtungsassistent konnte nicht gestartet werden.
    echo.
    echo Bitte pruefen Sie, ob Python installiert ist.
    echo Falls die Installation noch nicht ausgefuehrt wurde,
    echo starten Sie bitte zuerst:
    echo install.bat
    echo.
    pause
    exit /b
)

exit