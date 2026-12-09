@echo off
if defined LOGISIM_JAR if exist "%LOGISIM_JAR%" exit /b 0
for %%F in ("%~dp0..\logisim\logisim-evolution-3.7.2-all.jar" "%USERPROFILE%\Downloads\logisim-evolution-3.7.2-all.jar") do (
    if exist "%%~fF" (
        set "LOGISIM_JAR=%%~fF"
        exit /b 0
    )
)
echo Set LOGISIM_JAR to the full path of the Logisim Evolution 3.7.2 all-in-one JAR.
exit /b 1
