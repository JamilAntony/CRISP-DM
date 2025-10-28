# 📊 Analizador de Noticias - CRISP-DM

Sistema de análisis de tendencias en noticias utilizando la metodología CRISP-DM y técnicas de NLP.

## 🎯 Objetivo

Aplicar la metodología CRISP-DM para clasificar y analizar tendencias en noticias, transformando datos crudos en insights accionables.

## 🛠 Tecnologías

- **Python 3.8+**
- **spaCy** - Procesamiento de lenguaje natural
- **scikit-learn** - Machine Learning
- **Gensim** - Modelado de tópicos (LDA)
- **Streamlit** - Dashboard interactivo
- **Plotly** - Visualizaciones

## 🐧 Compatibilidad

Este proyecto es totalmente compatible con:
- ✅ **Linux Fedora** (configuración automatizada)
- ✅ **Windows** 
- ✅ **macOS**
- ✅ **Otros distribuciones Linux** (con adaptaciones menores)

## 📁 Estructura del Proyecto

```
crisp-dm/
├── 📄 README.md                 # Documentación del proyecto
├── 📄 requirements.txt          # Dependencias Python
├── 📄 config.py                 # Configuración general
├── 📄 run_analysis.py           # Script principal de análisis
├── 📄 install_models.py         # Instalador de modelos spaCy
├── 🐧 setup_fedora.sh           # Configuración automática para Fedora
├── 📁 src/                      # Código fuente
│   ├── 📄 processor.py          # Procesamiento de datos
│   ├── 📄 dashboard.py          # Dashboard Streamlit
│   └── 📄 utils.py              # Utilidades
├── 📁 scripts/                  # Scripts de ejecución para Linux
│   ├── 🔧 run_analysis.sh       # Ejecutar análisis
│   ├── 🌐 run_dashboard.sh      # Iniciar dashboard
│   └── 🛠️ install_dev_tools.sh  # Herramientas de desarrollo
├── 📁 data/                     # Datos del proyecto
│   ├── 📁 raw/                  # Datos crudos
│   ├── 📁 processed/            # Datos procesados
│   └── 📁 external/             # Datos externos
├── 📁 notebooks/                # Jupyter notebooks
├── 📁 docs/                     # Documentación
└── 📁 resultados/               # Resultados de análisis
```

## 🚀 Instalación

### 🐧 Para Linux Fedora (Recomendado - Automático)

1. **Clonar el repositorio:**
```bash
git clone <url-del-repositorio>
cd crisp-dm
```

2. **Ejecutar instalación automática:**
```bash
chmod +x setup_fedora.sh
./setup_fedora.sh
```

3. **Activar entorno virtual:**
```bash
source venv/bin/activate
```

¡Listo! El sistema estará completamente configurado.

### 🖥️ Para Windows

1. **Instalar Python 3.8+** desde [python.org](https://python.org)

2. **Crear entorno virtual:**
```cmd
python -m venv venv
venv\Scripts\activate
```

3. **Instalar dependencias:**
```cmd
pip install -r requirements.txt
python install_models.py
```

### 🍎 Para macOS

1. **Instalar Python con Homebrew:**
```bash
brew install python
```

2. **Crear entorno virtual:**
```bash
python3 -m venv venv
source venv/bin/activate
```

3. **Instalar dependencias:**
```bash
pip install -r requirements.txt
python install_models.py
```

## 🎮 Uso Rápido

### En Linux Fedora:

**Ejecutar análisis:**
```bash
./scripts/run_analysis.sh data/noticias.csv
```

**Iniciar dashboard:**
```bash
./scripts/run_dashboard.sh
```

### En Windows/macOS:

**Ejecutar análisis:**
```bash
python run_analysis.py data/noticias.csv --topics 6
```

**Iniciar dashboard:**
```bash
streamlit run src/dashboard.py
```

## 📊 Ejemplos de Uso

### Análisis Básico
```bash
# Linux Fedora
./scripts/run_analysis.sh datos.csv

# Windows/macOS
python run_analysis.py datos.csv
```

### Análisis Personalizado
```bash
# Linux Fedora
./scripts/run_analysis.sh datos.csv --topics 8 --output mi_analisis

# Windows/macOS
python run_analysis.py datos.csv --topics 8 --output mi_analisis
```

### Dashboard Interactivo
```bash
# Linux Fedora
./scripts/run_dashboard.sh

# Windows/macOS
streamlit run src/dashboard.py
```

## 🛠️ Herramientas de Desarrollo (Linux)

Para instalar herramientas adicionales de desarrollo en Fedora:

```bash
./scripts/install_dev_tools.sh
```

Esto instalará:
- Jupyter Lab
- Herramientas de linting (black, flake8, pylint)
- Testing (pytest)
- Herramientas del sistema

## 📋 Estructura del Dataset

El proyecto está optimizado para trabajar con datasets de noticias con la siguiente estructura específica:

### Columnas Requeridas:
- `article_id`: ID único del artículo
- `article_title`: Título del artículo
- `article_published_at`: Fecha de publicación (formato ISO)
- `source_name`: Nombre de la fuente (ej: "El Comercio", "DiarioCorreo", "CNN Español")
- `snapshot_title`: Título del snapshot
- `snapshot_abstract`: Resumen/abstract del contenido
- `category_name`: Categoría de la noticia (ej: "Política", "Economía", "Tecnología")
- `article_tags`: Etiquetas/tags separadas por comas

### Columnas Opcionales (utilizadas si están disponibles):
- `article_url`: URL del artículo
- `snapshot_published_at`: Fecha de publicación del snapshot
- `source_id`: ID de la fuente
- `category_id`: ID de la categoría
- `snapshot_authors`: Autores del contenido
- `snapshot_images_count`: Número de imágenes

### Fuentes Soportadas:
El sistema está optimizado para medios peruanos como:
- ✅ El Comercio
- ✅ DiarioCorreo 
- ✅ CNN Español
- ✅ La República
- ✅ Cualquier medio con estructura similar

### Formato de Archivo:
- **Formato**: CSV con encoding UTF-8
- **Separador**: Coma (,)
- **Tamaño**: Optimizado para datasets de 100-10,000 noticias
- **Idioma**: Español (procesamiento NLP optimizado)

## 🎯 Metodología CRISP-DM Implementada

1. **📊 Comprensión del Negocio**: Análisis de tendencias en noticias
2. **📈 Comprensión de Datos**: Exploración y validación de datasets
3. **🔧 Preparación de Datos**: Limpieza y preprocesamiento
4. **🤖 Modelado**: LDA para tópicos, TF-IDF para vectorización
5. **📋 Evaluación**: Métricas de calidad y coherencia
6. **🚀 Despliegue**: Dashboard interactivo con Streamlit

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -am 'Añadir nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## 🆘 Soporte

Para problemas específicos de Fedora, revisa:
- Los logs en `analisis.log`
- La configuración en `.env_fedora`
- Ejecuta `./setup_fedora.sh` nuevamente si hay problemas

## 🔗 Enlaces Útiles

- [Documentación de spaCy](https://spacy.io/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [CRISP-DM Methodology](https://www.datascience-pm.com/crisp-dm-2/)
```
