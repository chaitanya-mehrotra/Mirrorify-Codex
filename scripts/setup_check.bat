@echo off
setlocal
if defined ICARUS_BIN set "PATH=%ICARUS_BIN%;%PATH%"
if defined GTKWAVE_BIN set "PATH=%GTKWAVE_BIN%;%PATH%"
set "missing="
for %%T in (java python openssl iverilog vvp gtkwave) do (
    where %%T.exe 2>nul
    if errorlevel 1 (
        echo Missing %%T.exe.
        set "missing=1"
    )
)
call "%~dp0find_logisim.bat" || set "missing=1"
if defined missing exit /b 1
echo Required executable paths found. Run run_all_tests.bat to verify functionality.
