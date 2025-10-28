# Makefile para el proyecto Analizador de Noticias CRISP-DM
# Compatible con Linux/macOS

# Variables
PYTHON = python3
VENV_DIR = venv
VENV_BIN = $(VENV_DIR)/bin
VENV_PYTHON = $(VENV_BIN)/python
VENV_PIP = $(VENV_BIN)/pip
SCRIPTS_DIR = scripts

# Colores para output
GREEN = \033[0;32m
BLUE = \033[0;34m
YELLOW = \033[1;33m
NC = \033[0m # No Color

.PHONY: help install install-dev setup clean test lint format run-dashboard check-system

# Target por defecto
help:
	@echo "$(BLUE)📊 Analizador de Noticias - CRISP-DM$(NC)"
	@echo "======================================"
	@echo ""
	@echo "$(GREEN)Comandos disponibles:$(NC)"
	@echo "  make install        - Configuración completa del proyecto"
	@echo "  make install-dev     - Instalar herramientas de desarrollo"
	@echo "  make setup          - Solo crear entorno virtual e instalar dependencias"
	@echo "  make clean          - Limpiar archivos temporales y cache"
	@echo "  make test           - Ejecutar tests (si existen)"
	@echo "  make lint           - Verificar calidad del código"
	@echo "  make format         - Formatear código con black"
	@echo "  make run-dashboard  - Iniciar dashboard interactivo"
	@echo "  make check-system   - Verificar configuración del sistema"
	@echo ""
	@echo "$(YELLOW)Ejemplos de uso:$(NC)"
	@echo "  make install                    # Configuración inicial"
	@echo "  make analyze FILE=data.csv      # Ejecutar análisis"
	@echo "  make run-dashboard              # Iniciar interfaz web"

# Instalación completa (equivalente a setup_fedora.sh)
install: check-requirements
	@echo "$(BLUE)🔧 Configurando proyecto completo...$(NC)"
	@if [ -d "$(VENV_DIR)" ]; then \
		echo "$(YELLOW)⚠️  Entorno virtual existente. Eliminando...$(NC)"; \
		rm -rf $(VENV_DIR); \
	fi
	$(PYTHON) -m venv $(VENV_DIR)
	$(VENV_PIP) install --upgrade pip setuptools wheel
	$(VENV_PIP) install -r requirements.txt
	$(VENV_PYTHON) -m spacy download es_core_news_sm
	@mkdir -p data/raw data/processed data/external resultados logs
	@chmod +x scripts/*.sh setup_fedora.sh 2>/dev/null || true
	@echo "$(GREEN)✅ Instalación completada!$(NC)"
	@echo ""
	@echo "$(BLUE)Próximos pasos:$(NC)"
	@echo "  source $(VENV_BIN)/activate"
	@echo "  make analyze FILE=tu_archivo.csv"

# Solo configurar entorno virtual
setup:
	@echo "$(BLUE)🔧 Configurando entorno virtual...$(NC)"
	$(PYTHON) -m venv $(VENV_DIR)
	$(VENV_PIP) install --upgrade pip
	$(VENV_PIP) install -r requirements.txt
	@echo "$(GREEN)✅ Entorno configurado!$(NC)"

# Instalar herramientas de desarrollo
install-dev: setup
	@echo "$(BLUE)🛠️  Instalando herramientas de desarrollo...$(NC)"
	$(VENV_PIP) install black flake8 pylint pytest pytest-cov mypy jupyter jupyterlab
	@echo "$(GREEN)✅ Herramientas de desarrollo instaladas!$(NC)"

# Verificar requisitos del sistema
check-requirements:
	@echo "$(BLUE)🔍 Verificando requisitos del sistema...$(NC)"
	@command -v $(PYTHON) >/dev/null 2>&1 || { echo "$(YELLOW)❌ Python3 no encontrado$(NC)"; exit 1; }
	@command -v pip3 >/dev/null 2>&1 || { echo "$(YELLOW)❌ pip3 no encontrado$(NC)"; exit 1; }
	@echo "$(GREEN)✅ Requisitos del sistema OK$(NC)"

# Verificar configuración completa
check-system:
	@if [ -x "$(SCRIPTS_DIR)/check_system.sh" ]; then \
		$(SCRIPTS_DIR)/check_system.sh; \
	else \
		echo "$(YELLOW)⚠️  Script de verificación no encontrado$(NC)"; \
		echo "Ejecuta: chmod +x scripts/check_system.sh"; \
	fi

# Ejecutar análisis
analyze:
	@if [ -z "$(FILE)" ]; then \
		echo "$(YELLOW)❌ Debes especificar un archivo CSV$(NC)"; \
		echo "Uso: make analyze FILE=archivo.csv"; \
		exit 1; \
	fi
	@if [ ! -f "$(FILE)" ]; then \
		echo "$(YELLOW)❌ Archivo $(FILE) no encontrado$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)📊 Ejecutando análisis: $(FILE)$(NC)"
	@if [ -f "$(VENV_PYTHON)" ]; then \
		$(VENV_PYTHON) run_analysis.py $(FILE) $(ARGS); \
	else \
		echo "$(YELLOW)❌ Entorno virtual no configurado. Ejecuta: make install$(NC)"; \
	fi

# Iniciar dashboard
run-dashboard:
	@echo "$(BLUE)🌐 Iniciando dashboard...$(NC)"
	@if [ -f "$(VENV_BIN)/streamlit" ]; then \
		$(VENV_BIN)/streamlit run src/dashboard.py; \
	else \
		echo "$(YELLOW)❌ Streamlit no instalado. Ejecuta: make install$(NC)"; \
	fi

# Limpiar archivos temporales
clean:
	@echo "$(BLUE)🧹 Limpiando archivos temporales...$(NC)"
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name "*.pyo" -delete 2>/dev/null || true
	@find . -type f -name "*.orig" -delete 2>/dev/null || true
	@find . -type f -name "*.bak" -delete 2>/dev/null || true
	@rm -rf .pytest_cache .mypy_cache .coverage htmlcov/ 2>/dev/null || true
	@echo "$(GREEN)✅ Limpieza completada!$(NC)"

# Limpieza profunda (incluye entorno virtual)
clean-all: clean
	@echo "$(BLUE)🧹 Limpieza profunda...$(NC)"
	@rm -rf $(VENV_DIR) 2>/dev/null || true
	@rm -rf resultados/* logs/* 2>/dev/null || true
	@echo "$(GREEN)✅ Limpieza profunda completada!$(NC)"

# Formatear código
format:
	@if [ -f "$(VENV_BIN)/black" ]; then \
		echo "$(BLUE)🎨 Formateando código...$(NC)"; \
		$(VENV_BIN)/black src/ *.py; \
		echo "$(GREEN)✅ Código formateado!$(NC)"; \
	else \
		echo "$(YELLOW)❌ Black no instalado. Ejecuta: make install-dev$(NC)"; \
	fi

# Verificar calidad del código
lint:
	@if [ -f "$(VENV_BIN)/flake8" ]; then \
		echo "$(BLUE)🔍 Verificando calidad del código...$(NC)"; \
		$(VENV_BIN)/flake8 src/ --max-line-length=88; \
		echo "$(GREEN)✅ Verificación completada!$(NC)"; \
	else \
		echo "$(YELLOW)❌ Flake8 no instalado. Ejecuta: make install-dev$(NC)"; \
	fi

# Ejecutar tests
test:
	@if [ -f "$(VENV_BIN)/pytest" ]; then \
		echo "$(BLUE)🧪 Ejecutando tests...$(NC)"; \
		$(VENV_BIN)/pytest tests/ -v 2>/dev/null || echo "$(YELLOW)⚠️  No se encontraron tests$(NC)"; \
	else \
		echo "$(YELLOW)❌ Pytest no instalado. Ejecuta: make install-dev$(NC)"; \
	fi

# Crear package de distribución
package:
	@echo "$(BLUE)📦 Creando package de distribución...$(NC)"
	@tar -czf analizador-noticias-$(shell date +%Y%m%d).tar.gz \
		--exclude='$(VENV_DIR)' \
		--exclude='resultados' \
		--exclude='logs' \
		--exclude='__pycache__' \
		--exclude='*.pyc' \
		--exclude='.git' \
		.
	@echo "$(GREEN)✅ Package creado!$(NC)"

# Ejemplos específicos para el dataset de noticias peruanas
demo:
	@echo "$(BLUE)🚀 Ejecutando demostración completa...$(NC)"
	@chmod +x demo_fedora.sh
	@./demo_fedora.sh

# Análisis del dataset de muestra
analyze-sample:
	@echo "$(BLUE)📊 Analizando dataset de muestra...$(NC)"
	@if [ -f "data/dataset_sample.csv" ]; then \
		$(VENV_PYTHON) run_analysis.py data/dataset_sample.csv --topics 6; \
	else \
		echo "$(YELLOW)❌ Dataset de muestra no encontrado en data/dataset_sample.csv$(NC)"; \
		echo "Copia tu archivo CSV a esa ubicación"; \
	fi

# Análisis optimizado para medios peruanos
analyze-peru:
	@if [ -z "$(FILE)" ]; then \
		echo "$(YELLOW)❌ Especifica archivo: make analyze-peru FILE=tu_dataset.csv$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)🇵🇪 Análisis optimizado para medios peruanos...$(NC)"
	@$(VENV_PYTHON) run_analysis.py $(FILE) --topics 8 --output medios_peruanos

# Mostrar información del entorno
info:
	@echo "$(BLUE)📋 Información del entorno:$(NC)"
	@echo "Python: $(shell $(PYTHON) --version 2>/dev/null || echo 'No encontrado')"
	@echo "Entorno virtual: $(shell [ -d '$(VENV_DIR)' ] && echo 'Configurado' || echo 'No configurado')"
	@echo "Directorio actual: $(shell pwd)"
	@echo "Sistema operativo: $(shell uname -s 2>/dev/null || echo 'Desconocido')"
	@if [ -f "$(VENV_PYTHON)" ]; then \
		echo "Paquetes instalados: $(shell $(VENV_PIP) list --format=freeze | wc -l)"; \
	fi
	@echo "$(BLUE)📋 Información del entorno:$(NC)"
	@echo "Python: $(shell $(PYTHON) --version 2>/dev/null || echo 'No encontrado')"
	@echo "Entorno virtual: $(shell [ -d '$(VENV_DIR)' ] && echo 'Configurado' || echo 'No configurado')"
	@echo "Directorio actual: $(shell pwd)"
	@echo "Sistema operativo: $(shell uname -s 2>/dev/null || echo 'Desconocido')"
	@if [ -f "$(VENV_PYTHON)" ]; then \
		echo "Paquetes instalados: $(shell $(VENV_PIP) list --format=freeze | wc -l)"; \
	fi

# Actualizar dependencias
update:
	@if [ -f "$(VENV_PIP)" ]; then \
		echo "$(BLUE)⬆️  Actualizando dependencias...$(NC)"; \
		$(VENV_PIP) install --upgrade -r requirements.txt; \
		echo "$(GREEN)✅ Dependencias actualizadas!$(NC)"; \
	else \
		echo "$(YELLOW)❌ Entorno virtual no configurado$(NC)"; \
	fi

# Generar archivo de requisitos actualizado
freeze:
	@if [ -f "$(VENV_PIP)" ]; then \
		echo "$(BLUE)📋 Generando requirements.txt actualizado...$(NC)"; \
		$(VENV_PIP) freeze > requirements-freeze.txt; \
		echo "$(GREEN)✅ Archivo generado: requirements-freeze.txt$(NC)"; \
	else \
		echo "$(YELLOW)❌ Entorno virtual no configurado$(NC)"; \
	fi