@echo off
setlocal
pushd "%~dp0" || exit /b 1

py -3 -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1
if not errorlevel 1 (
    py -3 -m loadflow config.json --watch --open %*
    goto finished
)
python -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1
if not errorlevel 1 (
    python -m loadflow config.json --watch --open %*
    goto finished
)

echo LOADFLOW requires Python 3.11 or newer.
pause
popd
exit /b 1

:finished
set "result=%errorlevel%"
if not "%result%"=="0" pause
popd
exit /b %result%
