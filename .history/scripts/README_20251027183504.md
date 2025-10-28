# 🐧 Scripts para Linux

Este directorio contiene scripts específicos para facilitar el uso del proyecto en sistemas Linux, especialmente Fedora.

## 📋 Scripts Disponibles

### 🔧 `check_system.sh`
Verifica que el sistema tenga todos los requisitos necesarios.

```bash
./scripts/check_system.sh
```

**Verifica:**
- Sistema operativo (Fedora recomendado)
- Python 3.8+
- Dependencias del sistema
- Entorno virtual
- Paquetes Python instalados
- Modelo spaCy
- Estructura de directorios
- Permisos de archivos

### 📊 `run_analysis.sh`
Ejecuta el análisis de noticias con una interfaz amigable.

```bash
# Uso básico
./scripts/run_analysis.sh data/noticias.csv

# Con parámetros personalizados
./scripts/run_analysis.sh data/noticias.csv --topics 8 --output mi_analisis
```

**Características:**
- Activa automáticamente el entorno virtual
- Valida que el archivo CSV existe
- Proporciona mensajes informativos con colores
- Maneja errores graciosamente

### 🌐 `run_dashboard.sh`
Inicia el dashboard interactivo de Streamlit.

```bash
./scripts/run_dashboard.sh
```

**Características:**
- Verifica que Streamlit esté instalado
- Activa el entorno virtual automáticamente
- Abre el dashboard en `http://localhost:8501`
- Instrucciones claras para detener el servicio

### 🛠️ `install_dev_tools.sh`
Instala herramientas adicionales para desarrollo.

```bash
./scripts/install_dev_tools.sh
```

**Instala:**
- Herramientas del sistema: vim, nano, htop, tree, etc.
- Herramientas Python: jupyter, black, flake8, pytest, etc.
- Configura kernel de Jupyter

## 🎨 Características de los Scripts

### Colores y Formato
Todos los scripts utilizan colores para mejor legibilidad:
- 🔵 **Azul**: Información general
- 🟢 **Verde**: Operaciones exitosas
- 🟡 **Amarillo**: Advertencias
- 🔴 **Rojo**: Errores

### Gestión de Entorno Virtual
Los scripts detectan automáticamente si el entorno virtual está activo y lo activan si es necesario.

### Validación de Entrada
Verifican que los archivos existan y los parámetros sean válidos antes de ejecutar.

### Manejo de Errores
Proporcionan mensajes de error claros y códigos de salida apropiados.

## 📐 Permisos

Para hacer los scripts ejecutables:

```bash
# Todos los scripts
chmod +x scripts/*.sh

# Script individual
chmod +x scripts/run_analysis.sh
```

## 🔄 Flujo de Trabajo Típico

1. **Verificar sistema:**
   ```bash
   ./scripts/check_system.sh
   ```

2. **Ejecutar análisis:**
   ```bash
   ./scripts/run_analysis.sh data/mi_dataset.csv
   ```

3. **Ver resultados:**
   ```bash
   ./scripts/run_dashboard.sh
   ```

4. **Desarrollo (opcional):**
   ```bash
   ./scripts/install_dev_tools.sh
   ```

## 🐛 Solución de Problemas

### Script no ejecutable
```bash
chmod +x scripts/nombre_script.sh
```

### Error de entorno virtual
```bash
# Recrear entorno virtual
rm -rf venv
./setup_fedora.sh
```

### Puerto ocupado (dashboard)
```bash
# Verificar procesos en puerto 8501
sudo netstat -tlnp | grep :8501

# Matar proceso si es necesario
sudo kill -9 <PID>
```

### Dependencias faltantes
```bash
# Reinstalar dependencias
./setup_fedora.sh
```

## 📝 Personalización

### Variables de Entorno
Los scripts respetan las siguientes variables:

```bash
export PYTHON_PATH="./venv/bin/python"
export STREAMLIT_PATH="./venv/bin/streamlit"
export PROJECT_ROOT="/path/to/project"
```

### Configuración Personalizada
Edita `.linux_env` para personalizar el comportamiento:

```bash
# Cargar configuración personalizada
source .linux_env
```

## 🔗 Integración con Make

Los scripts se integran con el Makefile:

```bash
# Equivalencias
make analyze FILE=data.csv  # = ./scripts/run_analysis.sh data.csv
make run-dashboard          # = ./scripts/run_dashboard.sh
make check-system          # = ./scripts/check_system.sh
```

## 📚 Documentación Adicional

- Ver `../docs/FEDORA_GUIDE.md` para guía completa de Fedora
- Ver `../README.md` para documentación general del proyecto
- Ver `../Makefile` para comandos alternativos

---

💡 **Tip**: Estos scripts están optimizados para Fedora pero funcionan en la mayoría de distribuciones Linux con adaptaciones menores.