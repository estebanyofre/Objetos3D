@echo off
setlocal
cd /d "%~dp0"

rem Genera el paquete UPM de URP en dist\upm\com.objetos3d.ciudad.urp para llevar
rem la biblioteca a otro proyecto. Uso: crear-paquete-urp.cmd [version]
rem Con una version nueva, ajusta tambien el texto del CHANGELOG en
rem tools\export_unity_package.py antes de exportar.

set "VERSION=%~1"
if not defined VERSION set "VERSION=1.3.0"

py -3 -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>nul
if not errorlevel 1 (
    py -3 -B tools\export_unity_package.py URP --version %VERSION%
    goto resultado
)
python -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>nul
if not errorlevel 1 (
    python -B tools\export_unity_package.py URP --version %VERSION%
    goto resultado
)
echo Se necesita Python 3.9 o posterior para exportar el paquete.
pause
exit /b 1

:resultado
if errorlevel 1 (
    echo.
    echo La exportacion fallo. Revisa los mensajes de arriba.
    pause
    exit /b 1
)
echo.
echo Paquete listo en dist\upm\com.objetos3d.ciudad.urp (version %VERSION%).
echo Instalar en el otro proyecto: Window ^> Package Manager ^> + ^> Add package from disk,
echo eligiendo el package.json de esa carpeta.
echo No instalarlo en unity\URP ni unity\HDRP: comparten GUID con Assets\City\Generated.
pause
