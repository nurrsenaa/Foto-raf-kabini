@echo off
setlocal
title Foto Atolyesi
cd /d "%~dp0"
if not exist "app.py" goto zipten
if not exist "motor\varliklar\yuz_yunet.onnx" goto zipten

if exist ".venv\kuruldu.txt" goto calistir

set "PY="
py -3 -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>nul && set "PY=py -3"
if defined PY goto kur
python -c "import sys; sys.exit(sys.version_info < (3,10))" >nul 2>nul && set "PY=python"
if defined PY goto kur

echo.
echo  Bilgisayarda Python 3.10 veya ustu bulunamadi.
echo  Devam edersen Python 3.13 Microsoft'un winget araciyla kurulacak.
echo.
pause
winget install -e --id Python.Python.3.13 --scope user --accept-source-agreements --accept-package-agreements
set PY="%LocalAppData%\Programs\Python\Python313\python.exe"
if exist %PY% goto kur
echo.
echo  Python kurulamadi. https://www.python.org/downloads adresinden kur,
echo  kurulumda "Add python.exe to PATH" kutusunu isaretle, sonra bu dosyayi yeniden ac.
goto son

:kur
echo.
echo  Ilk kurulum yapiliyor. Internet hizina gore birkac dakika surebilir.
echo.
%PY% -m venv .venv
if errorlevel 1 goto hata
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto hata
echo tamam> ".venv\kuruldu.txt"

:calistir
echo.
echo  Uygulama aciliyor. Bu pencere acik kaldigi surece calisir.
".venv\Scripts\python.exe" app.py
if errorlevel 1 goto hata
goto son

:zipten
echo.
echo  Dosyalar eksik. Buyuk ihtimalle zip'in icinden calistirdin.
echo  Zip dosyasina sag tikla, "Tumunu ayikla" de, sonra cikan klasordeki BASLAT.bat dosyasini ac.
goto son

:hata
echo.
echo  Bir hata olustu. Yukaridaki yazinin ekran goruntusunu Claude'a gonder.

:son
echo.
pause
