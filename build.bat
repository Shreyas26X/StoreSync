@echo off
REM Builds a single-file Windows app: dist\StoreSync.exe
pip install -r requirements-dev.txt
pyinstaller --noconfirm --onefile --windowed --name StoreSync --paths src --collect-all pyzbar src\gui.py
echo.
echo Done. Your app is in the dist folder: dist\StoreSync.exe
pause
