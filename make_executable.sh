#!/bin/bash
# make_executable.sh - Hacer todos los scripts ejecutables

echo "🔧 Configurando permisos de ejecución..."

# Scripts principales
chmod +x setup_fedora.sh
chmod +x run_analysis.py

# Scripts en directorio scripts/
chmod +x scripts/run_analysis.sh
chmod +x scripts/run_dashboard.sh
chmod +x scripts/install_dev_tools.sh
chmod +x scripts/check_system.sh

# Este script también
chmod +x make_executable.sh

echo "✅ Permisos configurados correctamente"
echo ""
echo "Scripts ejecutables:"
echo "  📋 setup_fedora.sh"
echo "  📊 run_analysis.py"
echo "  📊 scripts/run_analysis.sh"
echo "  🌐 scripts/run_dashboard.sh"
echo "  🛠️  scripts/install_dev_tools.sh"
echo "  🔍 scripts/check_system.sh"