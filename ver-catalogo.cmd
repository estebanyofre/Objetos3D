@echo off
setlocal
cd /d "%~dp0"
py -3 -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>nul
if not errorlevel 1 (
    py -3 -B tools\serve_catalog.py --open-browser
    exit /b
)
python -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>nul
if not errorlevel 1 (
    python -B tools\serve_catalog.py --open-browser
    exit /b
)
set "BLENDER_PY=%ProgramFiles%\Blender Foundation\Blender 5.2\5.2\python\bin\python.exe"
if exist "%BLENDER_PY%" (
    "%BLENDER_PY%" -B tools\serve_catalog.py --open-browser
    exit /b
)
echo Se necesita Python 3.9 o posterior para abrir el catalogo.
pause
exit /b 1
