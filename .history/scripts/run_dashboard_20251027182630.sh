#!/bin/bash
# scripts/run_dashboard.sh - Script para ejecutar el dashboard en Linux

# Configuración de colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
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

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

# Verificar si el entorno virtual está activado
if [[ "$VIRTUAL_ENV" == "" ]]; then
    print_info "Activando entorno virtual..."
    source venv/bin/activate
fi

# Verificar que streamlit esté instalado
if ! command -v streamlit &> /dev/null; then
    print_error "Streamlit no está instalado o no está en el PATH"
    print_info "Instalando streamlit..."
    pip install streamlit
fi

print_info "Iniciando dashboard interactivo..."
print_success "Abriendo en el navegador: http://localhost:8501"

echo ""
print_warning "Para detener el dashboard, presiona Ctrl+C"
echo ""

# Ejecutar streamlit
streamlit run src/dashboard.py

print_info "Dashboard cerrado"