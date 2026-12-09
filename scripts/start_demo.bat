@echo off
setlocal
call "%~dp0setup_check.bat" || exit /b 1
call "%~dp0run_all_tests.bat" || exit /b 1
start "CRYPTOCORE Logisim" "%ComSpec%" /d /c call "%~dp0open_logisim.bat"
start "CRYPTOCORE GTKWave" "%ComSpec%" /d /c call "%~dp0open_round_trip_waveform.bat"
