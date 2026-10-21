@echo off
title Sistema de Gestion de Rifa de Alimentos (Python)
cd /d "%~dp0"

echo ========================================================
echo   Iniciando Sistema de Rifa de Alimentos (Python + SQLite)
echo ========================================================

:: Detectar comando de Python
set PYCMD=

where python >nul 2>nul
if %errorlevel% equ 0 (
    set PYCMD=python
) else (
    where py >nul 2>nul
    if %errorlevel% equ 0 (
        set PYCMD=py
    )
)

if "%PYCMD%"=="" (
    if exist "%LOCALAPPDATA%\Python\bin\python.exe" (
        set PYCMD="%LOCALAPPDATA%\Python\bin\python.exe"
    ) else if exist "%ProgramFiles%\LibreOffice\program\python.exe" (
        set PYCMD="%ProgramFiles%\LibreOffice\program\python.exe"
    )
)

if "%PYCMD%"=="" (
    echo [ERROR] No se pudo localizar Python automaticamente en el PATH.
    echo Asegurate de tener Python instalado y agregado a las variables de entorno.
    pause
    exit /b 1
)

echo Abriendo aplicacion en tu navegador...
start http://localhost:8000

echo Ejecutando servidor con: %PYCMD%
%PYCMD% server.py
pause
