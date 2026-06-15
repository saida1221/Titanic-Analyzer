@echo off


echo  Titanic Analyzer — Установка виртуальной среды



where conda >nul 2>&1
if %errorlevel% neq 0 (
    echo conda не найдена. Установите Anaconda и повторите попытку.
    pause
    exit /b 1
)

echo [1/3] Создание виртуальной среды titanic_analyzer...
call conda env create -f environment.yml
if %errorlevel% neq 0 (
    echo Не удалось создать среду. Проверьте environment.yml.
    pause
    exit /b 1
)

echo [2/3] Среда успешно создана.
echo [3/3] Установка завершена!
echo.
echo Для запуска приложения используйте: run.bat
pause
