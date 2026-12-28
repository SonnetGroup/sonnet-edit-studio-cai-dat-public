@echo off
rem Go SONNET Studio. Khong xoa video, san pham hay cai dat cua ban.
cd /d "%~dp0"
if not exist "app\.ban-cai" goto :eof
"%~dp0python\python.exe" "%~dp0cai.py" go
if errorlevel 1 exit /b 1
cd /d "%TEMP%"
rd /s /q "%~dp0python"
