#!/bin/bash
# scripts/install_dev_tools.sh - Herramientas adicionales para desarrollo en Fedora

# Configuración de colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[⚠]${NC} $1"
}

echo "🔧 INSTALACIÓN DE HERRAMIENTAS DE DESARROLLO"
echo "============================================="

# Verificar si estamos en Fedora
if ! command -v dnf &> /dev/null; then
    print_warning "Este script está diseñado para Fedora Linux"
    exit 1
fi

print_info "Instalando herramientas de desarrollo adicionales..."

# Herramientas del sistema
sudo dnf install -y \
    vim \
    nano \
    htop \
    tree \
    unzip \
    zip \
    curl \
    wget \
    jq

print_success "Herramientas del sistema instaladas"

# Activar entorno virtual si existe
if [ -d "venv" ]; then
    source venv/bin/activate
    
    print_info "Instalando herramientas de desarrollo Python..."
    
    # Herramientas de desarrollo Python
    pip install \
        jupyter \
        jupyterlab \
        ipykernel \
        black \
        flake8 \
        pylint \
        pytest \
        pytest-cov \
        mypy
    
    print_success "Herramientas de desarrollo Python instaladas"
    
    # Configurar Jupyter kernel
    python -m ipykernel install --user --name=noticias-analyzer --display-name="Analizador de Noticias"
    
    print_success "Kernel de Jupyter configurado"
else
    print_warning "Entorno virtual no encontrado. Ejecuta primero setup_fedora.sh"
fi

print_info "Para usar Jupyter Lab ejecuta:"
echo "  source venv/bin/activate"
echo "  jupyter lab"

print_success "Herramientas de desarrollo instaladas correctamente"