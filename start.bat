@echo off
chcp 65001 >nul
cd /d "%~dp0"

title INGA - AI Assistant

echo =================================
echo          ЗАПУСК ИНГИ
echo =================================

if exist ".venv_new\Scripts\python.exe" (
    set "PYTHON=.venv_new\Scripts\python.exe"
) else if exist ".venv\Scripts\python.exe" (
    set "PYTHON=.venv\Scripts\python.exe"
) else (
    echo ОШИБКА: виртуальное окружение не найдено!
    pause
    exit /b 1
)

echo Используется:
echo %PYTHON%
echo.

"%PYTHON%" main.py

echo.
echo Инга завершила работу.
pause