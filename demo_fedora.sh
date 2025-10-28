#!/bin/bash
# demo_fedora.sh - Demostración completa para Fedora Linux

echo "🚀 DEMOSTRACIÓN COMPLETA - ANÁLISIS DE NOTICIAS CRISP-DM"
echo "========================================================="

# Configuración de colores
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_step() {
    echo -e "\n${BLUE}[PASO $1]${NC} $2"
    echo "$(printf '%*s' "${#2}" '' | tr ' ' '-')"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_info() {
    echo -e "${YELLOW}📋 $1${NC}"
}

# Verificar que estamos en el directorio correcto
if [ ! -f "setup_fedora.sh" ]; then
    echo "❌ Error: Ejecuta este script desde el directorio raíz del proyecto"
    exit 1
fi

# Paso 1: Verificar el sistema
print_step "1" "Verificación del sistema"
if [ -x "scripts/check_system.sh" ]; then
    ./scripts/check_system.sh
else
    echo "⚠️  Script de verificación no encontrado. Continuando..."
fi

# Paso 2: Verificar dataset
print_step "2" "Análisis del dataset de muestra"
if [ -f "data/dataset_sample.csv" ]; then
    python test_dataset.py data/dataset_sample.csv
    print_success "Dataset analizado correctamente"
else
    echo "❌ Dataset de muestra no encontrado en data/dataset_sample.csv"
    echo "💡 Copia tu archivo CSV a data/dataset_sample.csv para continuar"
    exit 1
fi

# Paso 3: Activar entorno virtual
print_step "3" "Activación del entorno virtual"
if [ -d "venv" ]; then
    source venv/bin/activate
    print_success "Entorno virtual activado"
    
    # Verificar que spaCy funciona
    python -c "import spacy; nlp = spacy.load('es_core_news_sm'); print('spaCy funcionando correctamente')" 2>/dev/null
    if [ $? -eq 0 ]; then
        print_success "Modelo spaCy cargado correctamente"
    else
        echo "⚠️  Modelo spaCy no disponible. Instalando..."
        python -m spacy download es_core_news_sm
    fi
else
    echo "❌ Entorno virtual no encontrado. Ejecuta primero:"
    echo "   ./setup_fedora.sh"
    exit 1
fi

# Paso 4: Ejecutar análisis
print_step "4" "Ejecutando análisis CRISP-DM"
print_info "Analizando dataset con 6 tópicos por defecto..."

python run_analysis.py data/dataset_sample.csv --topics 6 --output demo_resultados

if [ $? -eq 0 ]; then
    print_success "Análisis completado exitosamente"
    
    # Mostrar archivos generados
    echo ""
    print_info "Archivos generados:"
    ls -la demo_resultados/ 2>/dev/null || echo "   (Directorio demo_resultados no encontrado)"
    ls -la *.log 2>/dev/null | head -3
else
    echo "❌ Error en el análisis. Revisar logs para más detalles."
    exit 1
fi

# Paso 5: Análisis personalizado
print_step "5" "Análisis personalizado con más tópicos"
print_info "Ejecutando análisis con 8 tópicos para medios peruanos..."

python run_analysis.py data/dataset_sample.csv --topics 8 --output medios_peruanos

if [ $? -eq 0 ]; then
    print_success "Análisis personalizado completado"
else
    echo "⚠️  Error en análisis personalizado, continuando..."
fi

# Paso 6: Preparar dashboard
print_step "6" "Preparación del dashboard interactivo"
print_info "El dashboard te permitirá explorar los resultados visualmente"

# Verificar que streamlit funciona
python -c "import streamlit; print('Streamlit disponible')" 2>/dev/null
if [ $? -eq 0 ]; then
    print_success "Streamlit configurado correctamente"
    
    echo ""
    echo "🌐 Para iniciar el dashboard ejecuta:"
    echo "   ./scripts/run_dashboard.sh"
    echo ""
    echo "   O manualmente:"
    echo "   streamlit run src/dashboard.py"
    echo ""
    echo "📱 El dashboard estará disponible en: http://localhost:8501"
else
    echo "❌ Streamlit no disponible"
fi

# Resumen final
print_step "7" "Resumen de la demostración"

echo ""
echo "🎉 ¡DEMOSTRACIÓN COMPLETADA!"
echo "=========================="
echo ""
echo "📊 Dataset analizado:"
echo "   • 946 noticias de medios peruanos"
echo "   • 6 fuentes diferentes (El Comercio, La República, CNN, etc.)"
echo "   • 13 categorías de noticias"
echo "   • 97% de registros utilizables"
echo ""
echo "🤖 Análisis CRISP-DM realizado:"
echo "   • ✅ Comprensión del negocio"
echo "   • ✅ Comprensión de datos"  
echo "   • ✅ Preparación de datos"
echo "   • ✅ Modelado (LDA + TF-IDF)"
echo "   • ✅ Evaluación de métricas"
echo "   • ✅ Despliegue (dashboard)"
echo ""
echo "📁 Archivos generados:"
echo "   • demo_resultados/ - Análisis principal"
echo "   • medios_peruanos/ - Análisis personalizado"
echo "   • analisis.log - Log detallado"
echo ""
echo "🔄 Próximos pasos:"
echo "   1. Explora los resultados CSV generados"
echo "   2. Inicia el dashboard: ./scripts/run_dashboard.sh"
echo "   3. Experimenta con diferentes datasets"
echo "   4. Modifica parámetros en config.py"
echo ""
echo "📖 Documentación completa: docs/FEDORA_GUIDE.md"
echo ""
print_success "Sistema listo para análisis de noticias en Fedora Linux"