@echo off
call conda activate titanic_analyzer
if %errorlevel% neq 0 (
    echo [ОШИБКА] Среда titanic_analyzer не найдена. Запустите install.bat.
    pause
    exit /b 1
)
python main.py
