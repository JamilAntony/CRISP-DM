# 🐧 Guía Específica para Fedora Linux

## Instalación Rápida

Para configurar el proyecto en Fedora Linux de manera automática:

```bash
# 1. Clonar el repositorio
git clone <url-repositorio>
cd crisp-dm

# 2. Ejecutar instalación automática
chmod +x setup_fedora.sh
./setup_fedora.sh

# 3. Activar entorno virtual
source venv/bin/activate
```

## Comandos Principales

### Análisis de Datos
```bash
# Análisis básico
./scripts/run_analysis.sh data/noticias.csv

# Análisis con parámetros personalizados
./scripts/run_analysis.sh data/noticias.csv --topics 8 --output resultados_custom
```

### Dashboard Interactivo
```bash
# Iniciar dashboard web
./scripts/run_dashboard.sh
```

### Herramientas de Desarrollo
```bash
# Instalar herramientas adicionales
./scripts/install_dev_tools.sh

# Iniciar Jupyter Lab
source venv/bin/activate
jupyter lab
```

## Dependencias del Sistema

El script `setup_fedora.sh` instala automáticamente:

### Paquetes del Sistema (via dnf)
- `python3` - Intérprete Python
- `python3-pip` - Gestor de paquetes Python
- `python3-devel` - Headers de desarrollo Python
- `python3-venv` - Entornos virtuales
- `gcc` / `gcc-c++` - Compiladores
- `make` - Herramienta de compilación
- `git` - Control de versiones
- `curl` / `wget` - Herramientas de descarga

### Paquetes Python (via pip)
- Todas las dependencias listadas en `requirements.txt`
- Modelo spaCy para español (`es_core_news_sm`)

## Estructura de Archivos Específicos para Linux

```
crisp-dm/
├── 🐧 setup_fedora.sh           # Configuración automática
├── 📄 .env_fedora               # Variables de entorno (auto-generado)
├── 📁 scripts/                  # Scripts de shell para Linux
│   ├── run_analysis.sh          # Ejecutar análisis
│   ├── run_dashboard.sh         # Dashboard web
│   └── install_dev_tools.sh     # Herramientas desarrollo
├── 📁 venv/                     # Entorno virtual Python
└── 📁 logs/                     # Archivos de log
```

## Variables de Entorno

El archivo `.env_fedora` contiene:

```bash
PYTHON_PATH=./venv/bin/python
STREAMLIT_PATH=./venv/bin/streamlit
PROJECT_ROOT=/path/to/project
DATA_DIR=/path/to/project/data
RESULTS_DIR=/path/to/project/resultados
LOGS_DIR=/path/to/project/logs
```

## Solución de Problemas Comunes

### Error: "dnf: command not found"
```bash
# Este script está diseñado específicamente para Fedora
# Para otras distribuciones, adapta los comandos:
# Ubuntu/Debian: apt-get install
# Arch Linux: pacman -S
# openSUSE: zypper install
```

### Error: "Modelo spaCy no encontrado"
```bash
# Reinstalar modelo manualmente
source venv/bin/activate
python -m spacy download es_core_news_sm
```

### Error: "Permission denied" en scripts
```bash
# Dar permisos de ejecución
chmod +x setup_fedora.sh
chmod +x scripts/*.sh
```

### Error: "Puerto 8501 ocupado" (Streamlit)
```bash
# Verificar procesos en el puerto
sudo netstat -tlnp | grep :8501

# Matar proceso si es necesario
sudo kill -9 <PID>

# O usar puerto diferente
streamlit run src/dashboard.py --server.port 8502
```

## Características Específicas de Linux

### Permisos y Seguridad
- Todos los scripts tienen permisos de ejecución configurados
- El entorno virtual está aislado del sistema
- Los logs se escriben con encoding UTF-8

### Rendimiento
- Aprovecha compilación nativa para numpy/scipy
- Mejor gestión de memoria en sistemas de 64-bit
- Paralelización optimizada en procesadores multi-core

### Integración del Sistema
- Variables de entorno configuradas automáticamente
- Paths absolutos para evitar problemas de rutas
- Compatibilidad con servicios systemd (opcional)

## Comandos de Mantenimiento

### Actualizar Dependencias
```bash
source venv/bin/activate
pip install --upgrade -r requirements.txt
```

### Limpiar Cache
```bash
# Limpiar cache de Python
find . -type d -name "__pycache__" -exec rm -rf {} +
find . -type f -name "*.pyc" -delete

# Limpiar cache de pip
pip cache purge
```

### Backup de Resultados
```bash
# Crear backup comprimido
tar -czf backup_resultados_$(date +%Y%m%d).tar.gz resultados/ logs/
```

### Monitoreo de Recursos
```bash
# Ver uso de CPU y memoria durante análisis
htop

# Ver espacio en disco
df -h

# Ver archivos más grandes
du -sh * | sort -h
```

## Integración con IDEs

### VS Code
```bash
# Instalar extensión Python
code --install-extension ms-python.python

# Abrir proyecto
code .
```

### PyCharm
- Configurar intérprete: `./venv/bin/python`
- Marcar `src/` como Sources Root
- Configurar ejecutor para `run_analysis.py`

## Servicios Opcionales

### Ejecutar como Servicio Systemd
```bash
# Crear archivo de servicio (opcional)
sudo tee /etc/systemd/system/noticias-dashboard.service > /dev/null <<EOF
[Unit]
Description=Dashboard de Análisis de Noticias
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$(pwd)
Environment=PATH=$(pwd)/venv/bin
ExecStart=$(pwd)/venv/bin/streamlit run src/dashboard.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# Habilitar y iniciar servicio
sudo systemctl enable noticias-dashboard.service
sudo systemctl start noticias-dashboard.service
```

## Análisis de Rendimiento

### Profiling de Python
```bash
# Instalar herramientas de profiling
pip install line_profiler memory_profiler

# Ejecutar con profiling
python -m cProfile -s cumulative run_analysis.py data.csv
```

### Monitoreo en Tiempo Real
```bash
# Instalar htop si no está disponible
sudo dnf install htop

# Monitorear durante ejecución
htop
```

¡El proyecto está completamente optimizado para Fedora Linux!