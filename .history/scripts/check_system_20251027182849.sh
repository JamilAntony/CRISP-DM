#!/bin/bash
# scripts/check_system.sh - Verificación del sistema en Fedora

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

echo "🔍 VERIFICACIÓN DEL SISTEMA"
echo "=========================="

# Verificar OS
print_info "Verificando sistema operativo..."
if [ -f /etc/fedora-release ]; then
    FEDORA_VERSION=$(cat /etc/fedora-release)
    print_success "Detectado: $FEDORA_VERSION"
else
    print_warning "No se detectó Fedora Linux"
    echo "Este proyecto está optimizado para Fedora pero puede funcionar en otras distribuciones"
fi

# Verificar DNF
print_info "Verificando gestor de paquetes..."
if command -v dnf &> /dev/null; then
    DNF_VERSION=$(dnf --version | head -1)
    print_success "DNF disponible: $DNF_VERSION"
else
    print_error "DNF no encontrado"
fi

# Verificar Python
print_info "Verificando Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    print_success "$PYTHON_VERSION"
    
    # Verificar versión mínima
    PYTHON_MAJOR=$(python3 -c 'import sys; print(sys.version_info.major)')
    PYTHON_MINOR=$(python3 -c 'import sys; print(sys.version_info.minor)')
    
    if [ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -ge 8 ]; then
        print_success "Versión de Python compatible (3.8+)"
    else
        print_warning "Se recomienda Python 3.8 o superior"
    fi
else
    print_error "Python3 no encontrado"
fi

# Verificar pip
print_info "Verificando pip..."
if command -v pip3 &> /dev/null; then
    PIP_VERSION=$(pip3 --version)
    print_success "pip disponible: $PIP_VERSION"
else
    print_error "pip3 no encontrado"
fi

# Verificar git
print_info "Verificando git..."
if command -v git &> /dev/null; then
    GIT_VERSION=$(git --version)
    print_success "$GIT_VERSION"
else
    print_warning "Git no encontrado (recomendado para clonar repositorio)"
fi

# Verificar herramientas de compilación
print_info "Verificando herramientas de compilación..."
if command -v gcc &> /dev/null; then
    GCC_VERSION=$(gcc --version | head -1)
    print_success "GCC disponible: $GCC_VERSION"
else
    print_warning "GCC no encontrado (necesario para compilar paquetes Python)"
fi

# Verificar entorno virtual
print_info "Verificando entorno virtual..."
if [ -d "venv" ]; then
    print_success "Entorno virtual encontrado en ./venv"
    
    if [ -f "venv/bin/python" ]; then
        VENV_PYTHON_VERSION=$(./venv/bin/python --version)
        print_success "Python en venv: $VENV_PYTHON_VERSION"
    fi
    
    # Verificar paquetes instalados
    if [ -f "venv/bin/pip" ]; then
        print_info "Verificando paquetes Python instalados..."
        
        # Paquetes críticos
        CRITICAL_PACKAGES=("pandas" "numpy" "spacy" "streamlit" "scikit-learn")
        
        for package in "${CRITICAL_PACKAGES[@]}"; do
            if ./venv/bin/python -c "import $package" 2>/dev/null; then
                VERSION=$(./venv/bin/python -c "import $package; print(getattr($package, '__version__', 'N/A'))" 2>/dev/null)
                print_success "$package $VERSION"
            else
                print_error "$package no instalado"
            fi
        done
    fi
else
    print_warning "Entorno virtual no encontrado"
    echo "Ejecuta: ./setup_fedora.sh para configurar"
fi

# Verificar modelo spaCy
print_info "Verificando modelo spaCy..."
if [ -d "venv" ] && [ -f "venv/bin/python" ]; then
    if ./venv/bin/python -c "import spacy; spacy.load('es_core_news_sm')" 2>/dev/null; then
        print_success "Modelo spaCy es_core_news_sm disponible"
    else
        print_error "Modelo spaCy no encontrado"
        echo "Ejecuta: python -m spacy download es_core_news_sm"
    fi
fi

# Verificar estructura de directorios
print_info "Verificando estructura del proyecto..."
REQUIRED_DIRS=("src" "data" "scripts" "docs")
REQUIRED_FILES=("requirements.txt" "config.py" "run_analysis.py")

for dir in "${REQUIRED_DIRS[@]}"; do
    if [ -d "$dir" ]; then
        print_success "Directorio $dir/ existe"
    else
        print_error "Directorio $dir/ no encontrado"
    fi
done

for file in "${REQUIRED_FILES[@]}"; do
    if [ -f "$file" ]; then
        print_success "Archivo $file existe"
    else
        print_error "Archivo $file no encontrado"
    fi
done

# Verificar permisos de scripts
print_info "Verificando permisos de scripts..."
SCRIPTS=("setup_fedora.sh" "scripts/run_analysis.sh" "scripts/run_dashboard.sh")

for script in "${SCRIPTS[@]}"; do
    if [ -f "$script" ]; then
        if [ -x "$script" ]; then
            print_success "$script es ejecutable"
        else
            print_warning "$script no es ejecutable"
            echo "Ejecuta: chmod +x $script"
        fi
    else
        print_error "$script no encontrado"
    fi
done

# Verificar espacio en disco
print_info "Verificando espacio en disco..."
AVAILABLE_SPACE=$(df . | tail -1 | awk '{print $4}')
AVAILABLE_GB=$((AVAILABLE_SPACE / 1024 / 1024))

if [ "$AVAILABLE_GB" -gt 2 ]; then
    print_success "Espacio disponible: ${AVAILABLE_GB}GB"
else
    print_warning "Poco espacio disponible: ${AVAILABLE_GB}GB"
    echo "Se recomiendan al menos 2GB libres"
fi

# Verificar memoria RAM
print_info "Verificando memoria RAM..."
TOTAL_RAM=$(free -g | awk '/^Mem:/{print $2}')
if [ "$TOTAL_RAM" -gt 2 ]; then
    print_success "RAM total: ${TOTAL_RAM}GB"
else
    print_warning "RAM limitada: ${TOTAL_RAM}GB"
    echo "Se recomiendan al menos 4GB para análisis grandes"
fi

# Resumen final
echo ""
echo "=========================="
echo "📋 RESUMEN DE VERIFICACIÓN"
echo "=========================="

if command -v python3 &> /dev/null && [ -d "venv" ] && [ -f "requirements.txt" ]; then
    print_success "Sistema listo para ejecutar el proyecto"
    echo ""
    echo "Para comenzar:"
    echo "1. source venv/bin/activate"
    echo "2. ./scripts/run_analysis.sh data/tu_archivo.csv"
    echo "3. ./scripts/run_dashboard.sh"
else
    print_warning "Sistema requiere configuración"
    echo ""
    echo "Para configurar:"
    echo "1. ./setup_fedora.sh"
    echo "2. source venv/bin/activate"
fi

echo ""
print_info "Para ver más detalles, consulta: docs/FEDORA_GUIDE.md"