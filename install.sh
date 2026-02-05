#!/usr/bin/env bash

set -e  # corta si algo falla

PYTHON_VERSION="3.10"
VENV_DIR="venv"

echo "🐍 Verificando Python $PYTHON_VERSION..."

# Detectar python
if command -v python$PYTHON_VERSION &>/dev/null; then
    PYTHON=python$PYTHON_VERSION
elif command -v py &>/dev/null; then
    PYTHON="py -$PYTHON_VERSION"
else
    echo "❌ Python $PYTHON_VERSION no encontrado"
    exit 1
fi

echo "✅ Usando: $PYTHON"

# Crear venv si no existe
if [ ! -d "$VENV_DIR" ]; then
    echo "📦 Creando entorno virtual..."
    $PYTHON -m venv $VENV_DIR
else
    echo "📦 Entorno virtual ya existe"
fi

# Activar venv
echo "⚡ Activando entorno virtual..."
source $VENV_DIR/bin/activate 2>/dev/null || source $VENV_DIR/Scripts/activate


# Instalar dependencias
echo "📚 Instalando dependencias..."
pip install -r requirements.txt

echo "🎉 Instalación completada"
