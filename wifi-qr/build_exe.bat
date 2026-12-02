
@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt pyinstaller -q
py -m PyInstaller --noconsole --onefile --name WiFiQR wifi_qr\__main__.py
echo Done: dist\WiFiQR.exe
