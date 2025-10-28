#!/bin/bash
# setup_fedora.sh - Script de instalación para Fedora Linux
# Analizador de Noticias - CRISP-DM

set -e  # Salir si cualquier comando falla

echo "🐧 CONFIGURACIÓN PARA FEDORA LINUX"
echo "=========================================="

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[⚠]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

# Verificar si estamos en Fedora
if ! command -v dnf &> /dev/null; then
    print_error "Este script está diseñado para Fedora Linux (requiere dnf)"
    exit 1
fi

print_status "Detectado sistema Fedora Linux"

# 1. Actualizar sistema
print_status "Actualizando sistema..."
sudo dnf update -y

# 2. Instalar Python y herramientas de desarrollo
print_status "Instalando Python y herramientas de desarrollo..."
sudo dnf install -y \
    python3 \
    python3-pip \
    python3-devel \
    python3-venv \
    gcc \
    gcc-c++ \
    make \
    git \
    curl \
    wget

print_success "Dependencias del sistema instaladas"

# 3. Crear entorno virtual
print_status "Creando entorno virtual..."
if [ -d "venv" ]; then
    print_warning "El entorno virtual ya existe. Eliminando..."
    rm -rf venv
fi

python3 -m venv venv
source venv/bin/activate

print_success "Entorno virtual creado y activado"

# 4. Actualizar pip
print_status "Actualizando pip..."
pip install --upgrade pip setuptools wheel

# 5. Instalar dependencias Python
print_status "Instalando dependencias de Python..."
pip install -r requirements.txt

# 6. Instalar modelo de spaCy
print_status "Instalando modelo de spaCy para español..."
python -m spacy download es_core_news_sm

# 7. Crear directorios necesarios
print_status "Creando estructura de directorios..."
mkdir -p data/raw data/processed data/external
mkdir -p resultados
mkdir -p logs

# 8. Hacer scripts ejecutables
print_status "Configurando permisos de scripts..."
chmod +x setup_fedora.sh
chmod +x run_analysis.py
chmod +x scripts/run_dashboard.sh
chmod +x scripts/run_analysis.sh

print_success "Permisos configurados"

# 9. Crear archivo de configuración del entorno
print_status "Creando configuración del entorno..."
cat > .env_fedora << EOF
# Configuración para Fedora Linux
PYTHON_PATH=./venv/bin/python
STREAMLIT_PATH=./venv/bin/streamlit
PROJECT_ROOT=$(pwd)
DATA_DIR=$(pwd)/data
RESULTS_DIR=$(pwd)/resultados
LOGS_DIR=$(pwd)/logs
EOF

print_success "Archivo de configuración creado"

# 10. Verificar instalación
print_status "Verificando instalación..."

echo "Verificando Python..."
python --version

echo "Verificando spaCy..."
python -c "import spacy; nlp = spacy.load('es_core_news_sm'); print('spaCy OK')"

echo "Verificando pandas..."
python -c "import pandas; print(f'pandas {pandas.__version__} OK')"

echo "Verificando streamlit..."
python -c "import streamlit; print(f'streamlit {streamlit.__version__} OK')"

print_success "¡Instalación completada exitosamente!"

echo ""
echo "=========================================="
echo "🎯 PRÓXIMOS PASOS:"
echo "=========================================="
echo "1. Activar el entorno virtual:"
echo "   source venv/bin/activate"
echo ""
echo "2. Ejecutar análisis:"
echo "   ./scripts/run_analysis.sh datos.csv"
echo ""
echo "3. Iniciar dashboard:"
echo "   ./scripts/run_dashboard.sh"
echo ""
echo "4. Para desactivar el entorno virtual:"
echo "   deactivate"
echo ""
print_success "¡El proyecto está listo para usar en Fedora!"