#!/usr/bin/env bash

set -e

VENV_DIR="venv"

# Verificar que el venv exista
if [ ! -d "$VENV_DIR" ]; then
    echo "❌ No existe el entorno virtual ($VENV_DIR)"
    echo "👉 Ejecuta primero install.sh"
    exit 1
fi

# Activar entorno virtual (Linux / Mac / Windows Git Bash)
echo "⚡ Activando entorno virtual..."
source $VENV_DIR/bin/activate 2>/dev/null || source $VENV_DIR/Scripts/activate

# Ejecutar proyecto
echo "🚀 Ejecutando proyecto..."
python main.py
