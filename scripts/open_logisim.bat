@echo off
setlocal
call "%~dp0find_logisim.bat" || exit /b 1
where java.exe >nul 2>&1 || (echo Java is required. & exit /b 1)
java -jar "%LOGISIM_JAR%" "%~dp0..\logisim\CRYPTOCORE.circ"
exit /b %errorlevel%
