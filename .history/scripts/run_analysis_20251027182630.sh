#!/bin/bash
# scripts/run_analysis.sh - Script para ejecutar el análisis en Linux

# Configuración de colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m'

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

# Verificar si el entorno virtual está activado
if [[ "$VIRTUAL_ENV" == "" ]]; then
    print_info "Activando entorno virtual..."
    source venv/bin/activate
fi

# Verificar que se proporcione el archivo CSV
if [ $# -eq 0 ]; then
    print_error "Uso: $0 <archivo.csv> [opciones]"
    echo ""
    echo "Ejemplos:"
    echo "  $0 data/noticias.csv"
    echo "  $0 data/noticias.csv --topics 8"
    echo "  $0 data/noticias.csv --topics 5 --output mi_analisis"
    exit 1
fi

CSV_FILE=$1
shift  # Remover el primer argumento para pasar el resto a Python

# Verificar que el archivo CSV existe
if [ ! -f "$CSV_FILE" ]; then
    print_error "El archivo $CSV_FILE no existe"
    exit 1
fi

print_info "Iniciando análisis de noticias..."
print_info "Archivo: $CSV_FILE"

# Ejecutar el análisis
python run_analysis.py "$CSV_FILE" "$@"

if [ $? -eq 0 ]; then
    print_success "Análisis completado exitosamente"
    echo ""
    print_info "Para ver el dashboard interactivo ejecuta:"
    echo "  ./scripts/run_dashboard.sh"
else
    print_error "Error durante el análisis"
    exit 1
fi