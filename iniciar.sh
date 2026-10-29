#!/bin/bash
# Script de inicio para entornos Linux / macOS

echo "======================================================="
echo "  Iniciando Sistema de Rifa de Alimentos (Python)"
echo "======================================================="

# Detectar python3 o python
if command -v python3 &>/dev/null; then
    PYCMD=python3
elif command -v python &>/dev/null; then
    PYCMD=python
else
    echo "[ERROR] No se encontró Python 3 instalado."
    exit 1
fi

echo "Iniciando servidor en http://localhost:8000 ..."
$PYCMD server.py
