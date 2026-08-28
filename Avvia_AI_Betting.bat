@echo off
echo ==============================================
echo       Avvio Intelligenza Artificiale
echo ==============================================
echo.
echo Pulisco i vecchi server rimasti aperti...
taskkill /F /IM pythonw.exe >nul 2>&1
taskkill /F /IM python.exe >nul 2>&1

echo.
echo Il nuovo server sta partendo in background...
start "" pythonw.exe "c:\calcio\api.py"

timeout /t 3 /nobreak >nul

echo.
echo Apro la tua Dashboard Privata...
start "" "http://127.0.0.1:5000"

echo.
echo Fatto! Puoi chiudere questa finestra.
echo Il server si spegnera' da solo 60 secondi dopo
echo che avrai chiuso la pagina nel browser.
timeout /t 5 >nul
