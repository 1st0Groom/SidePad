@echo off
setlocal
cd /d "%~dp0"
python portable\bundle.py || exit /b 1
set "CMAKE=C:\Program Files\Microsoft Visual Studio\2022\Community\Common7\IDE\CommonExtensions\Microsoft\CMake\CMake\bin\cmake.exe"
if not exist "%CMAKE%" set "CMAKE=cmake"
"%CMAKE%" -S native -B standalone -G "Visual Studio 17 2022" -A x64 -DSIDEPAD_PORTABLE=ON -DOPENSSL_ROOT_DIR="%CD%\deps\Library" -DOPENSSL_CRYPTO_LIBRARY="%CD%\deps\Library\lib\libcrypto.lib" || exit /b 1
"%CMAKE%" --build standalone --config Release -j 1 || exit /b 1
copy /Y standalone\Release\SidePad.exe distribution\SidePad.exe
