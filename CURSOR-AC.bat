@echo off
setlocal
title Foto Atolyesi - Cursor
cd /d "%~dp0"
if not exist "app.py" goto zipten
set "C=%LocalAppData%\Programs\cursor\Cursor.exe"
if exist "%C%" goto ac
set "C=%ProgramFiles%\cursor\Cursor.exe"
if exist "%C%" goto ac
where cursor >nul 2>nul
if errorlevel 1 goto yok
call cursor "%~dp0."
goto bitti
:ac
start "" "%C%" "%~dp0."
goto bitti
:yok
echo.
echo  Cursor bu bilgisayarda bulunamadi.
echo  https://cursor.com adresinden kur, sonra bu dosyayi yeniden ac.
echo  Kuruluysa: Cursor'u ac, File - Open Folder de ve su klasoru sec:
echo  %~dp0
echo.
pause
goto bitti
:zipten
echo.
echo  Zip'in icinden calistirdin. Once zip'e sag tikla, "Tumunu ayikla" de,
echo  sonra cikan klasordeki CURSOR-AC.bat dosyasini ac.
echo.
pause
:bitti
