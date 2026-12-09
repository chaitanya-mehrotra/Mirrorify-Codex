@echo off
setlocal
call "%~dp0find_logisim.bat" || exit /b 1
where java.exe >nul 2>&1 || (echo A Java 17 or newer JDK is required. & exit /b 1)
where python.exe >nul 2>&1 || (echo Python 3.10 or newer is required. & exit /b 1)
where openssl.exe >nul 2>&1 || (echo OpenSSL is required. & exit /b 1)
pushd "%~dp0.." || exit /b 1
if not exist "waveforms\.run" mkdir "waveforms\.run" || goto fail
python "test\reference_vectors.py" "waveforms\.run\vectors.txt" || goto fail
python "logisim\reference_sboxes.py" "waveforms\.run\sboxes.txt" || goto fail
java -Xmx512m -Djava.awt.headless=true -cp "%LOGISIM_JAR%" "logisim\VerifyCircuit.java" "logisim\CRYPTOCORE.circ" "waveforms\.run\sboxes.txt" "waveforms\.run\vectors.txt" || goto fail
popd
exit /b 0

:fail
echo Logisim verification failed.
popd
exit /b 1
