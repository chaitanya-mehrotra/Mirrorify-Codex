@echo off
setlocal
if defined GTKWAVE_BIN set "PATH=%GTKWAVE_BIN%;%PATH%"
where gtkwave.exe >nul 2>&1 || (echo GTKWave missing. Add it to PATH or set GTKWAVE_BIN. & exit /b 1)
pushd "%~dp0..\waveforms" || exit /b 1
if not exist "%~1.vcd" (
    echo Missing %~1.vcd. Run the matching simulation first.
    popd
    exit /b 1
)
gtkwave "%~1.vcd" "%~1.gtkw"
set "result=%errorlevel%"
popd
exit /b %result%
