@echo off
title Group 4 - One-Click Race System Launcher
color 0B
cd /d "%~dp0"

echo ============================================================
echo   GROUP 4 OS TIMING SYSTEM - ONE-CLICK LAUNCHER
echo ============================================================
echo.

:: 1. Matikan proses lama
taskkill /f /im cloudflared.exe >nul 2>&1
taskkill /f /im python.exe >nul 2>&1
taskkill /f /im py.exe >nul 2>&1
timeout /t 1 /nobreak >nul

:: 2. Kesan perintah Python yang sah pada PC ini
set "PY_CMD="
if exist ".venv\Scripts\python.exe" (
    set "PY_CMD=.venv\Scripts\python.exe"
) else if exist "venv\Scripts\python.exe" (
    set "PY_CMD=venv\Scripts\python.exe"
) else (
    python --version >nul 2>&1
    if not errorlevel 1 (
        set "PY_CMD=python"
    ) else (
        py --version >nul 2>&1
        if not errorlevel 1 (
            set "PY_CMD=py"
        )
    )
)

if not defined PY_CMD (
    color 0C
    echo [RALAT KRITIKAL] Python tidak dijumpai pada komputer ini!
    pause
    exit /b
)

:: 3. Jalankan Server Flask & simpan log jika ada ralat
echo [1/3] Memulakan Server Pusat (%PY_CMD% src\app.py)...
if exist flask.log del flask.log
start "Flask_OS_Server" /min cmd /c "%PY_CMD% src\app.py > flask.log 2>&1"
timeout /t 3 /nobreak >nul

:: Semak sama ada port 5000 berjaya mendengar (LISTENING)
netstat -ano | findstr ":5000" | findstr "LISTENING" >nul
if errorlevel 1 (
    color 0C
    echo.
    echo [RALAT] Server Python gagal bermula pada Port 5000!
    echo Butiran ralat dari flask.log:
    echo ------------------------------------------------------------
    if exist flask.log type flask.log
    echo ------------------------------------------------------------
    pause
    exit /b
)

:: 4. Jalankan Cloudflare Tunnel
echo [2/3] Membina Terowong HTTPS Selamat (Cloudflare Tunnel)...
if exist tunnel.log del tunnel.log

if exist "cloudflared.exe" (
    start "Cloudflare_Tunnel" /min cmd /c "cloudflared.exe tunnel --url http://127.0.0.1:5000 --logfile tunnel.log"
) else (
    start "Cloudflare_Tunnel" /min cmd /c "cloudflared tunnel --url http://127.0.0.1:5000 --logfile tunnel.log"
)

:: 5. Tunggu URL trycloudflare.com dijana
echo [3/3] Menunggu pautan telefon marshal dijana...
set "MARSHAL_URL="
for /L %%i in (1,1,15) do (
    if not defined MARSHAL_URL (
        timeout /t 1 /nobreak >nul
        for /f "usebackq tokens=*" %%u in (`powershell -NoProfile -Command "if (Test-Path 'tunnel.log') { $m = Select-String -Path 'tunnel.log' -Pattern 'https://[a-zA-Z0-9-]+\.trycloudflare\.com'; if ($m) { $m.Matches[0].Value } }"`) do (
            set "MARSHAL_URL=%%u"
        )
    )
)

echo.
if defined MARSHAL_URL (
    echo ============================================================
    echo   SISTEM SEDIA DIGUNAKAN!
    echo   Link Telefon Marshal : %MARSHAL_URL%
    echo ============================================================
    start "" "http://127.0.0.1:5000/?marshal_url=%MARSHAL_URL%"
) else (
    echo [AMARAN] Terowong Cloudflare mengambil masa lebih lama.
    echo Membuka papan pemuka tempatan...
    start "" "http://127.0.0.1:5000"
)

echo.
echo JANGAN TUTUP tetingkap hitam ini semasa acara berlangsung.
echo Tekan mana-mana kekunci apabila acara tamat untuk menutup semua sistem.
pause >nul

taskkill /f /im cloudflared.exe >nul 2>&1
taskkill /f /im python.exe >nul 2>&1
taskkill /f /im py.exe >nul 2>&1
