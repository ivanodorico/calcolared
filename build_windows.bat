@echo off
REM Script per creare l'eseguibile Windows
REM Requisiti: Python 3.x installato con tkinter

echo Installazione PyInstaller...
pip install pyinstaller

echo.
echo Creazione eseguibile...
pyinstaller --onefile --windowed --name "Calcolatore IRPEF" calcolatore_irpef.py

echo.
echo Build completata!
echo L'eseguibile si trova in: dist\Calcolatore IRPEF.exe
pause
