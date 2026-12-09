@echo off
setlocal
for %%T in (encryption decryption round_trip) do (
    call "%~dp0run_hdl.bat" %%T
    if errorlevel 1 exit /b 1
)
call "%~dp0run_logisim_tests.bat"
exit /b %errorlevel%
