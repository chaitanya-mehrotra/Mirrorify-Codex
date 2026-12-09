@echo off
setlocal
pushd "%~dp0.." || exit /b 1
if defined ICARUS_BIN set "PATH=%ICARUS_BIN%;%PATH%"
where iverilog.exe >nul 2>&1 || (echo Icarus Verilog missing. Add its bin folder to PATH or set ICARUS_BIN. & goto fail)
where vvp.exe >nul 2>&1 || (echo vvp.exe missing from PATH. & goto fail)
set "mode=%~1"
if "%mode%"=="encryption" goto legacy
if "%mode%"=="decryption" goto legacy
if "%mode%"=="round_trip" goto roundtrip
echo Expected encryption, decryption or round_trip.
goto fail

:legacy
set "bench=aes_%mode%_testbench"
set "vcd=%mode%_test.vcd"
goto compile

:roundtrip
where python.exe >nul 2>&1 || (echo Python 3.10 or newer is required. & goto fail)
where openssl.exe >nul 2>&1 || (echo OpenSSL is required for independent reference vectors. & goto fail)
set "bench=round_trip_testbench"
set "vcd=round_trip.vcd"

:compile
if not exist "waveforms\.run" mkdir "waveforms\.run" || goto fail
iverilog -g2012 -o "waveforms\.run\%mode%.vvp" "hdl\aes128_nist.v" "hdl\aes128_decrypt.v" "test\%bench%.v" || goto fail
pushd "waveforms\.run" || goto fail
if "%mode%"=="round_trip" (
    python "..\..\test\reference_vectors.py" "vectors.txt"
    if errorlevel 1 goto fail_run
)
vvp "%mode%.vvp" +vectors=vectors.txt || goto fail_run
copy /y "%vcd%" "..\%mode%.vcd" >nul || goto fail_run
popd
popd
exit /b 0

:fail_run
popd
:fail
echo HDL run failed.
popd
exit /b 1
