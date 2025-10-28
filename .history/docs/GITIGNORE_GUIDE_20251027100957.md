# Documentación del .gitignore

## Estructura del .gitignore

El archivo `.gitignore` ha sido organizado en secciones temáticas para facilitar su mantenimiento:

### 🐍 **ENTORNOS VIRTUALES Y PYTHON**
- Entornos virtuales (`venv/`, `env/`, etc.)
- Archivos Python compilados (`__pycache__/`, `*.pyc`)
- Archivos de distribución y packaging

### 📊 **ARCHIVOS DE DATOS Y MODELOS**
- Datasets grandes (`.csv` en carpetas de datos)
- Modelos entrenados (`.pkl`, `.joblib`, `.h5`)
- Caches de librerías ML (sklearn, gensim, spacy)
- Archivos temporales de procesamiento

### 📝 **LOGS Y CONFIGURACIÓN**
- Archivos de log (`*.log`, `analisis.log`)
- Configuraciones sensibles (`.env`, `secrets.json`)
- API keys y credenciales

### 🌐 **STREAMLIT Y WEB**
- Cache de Streamlit (`.streamlit/`)
- Archivos de aplicaciones web

### 📔 **JUPYTER NOTEBOOKS**
- Checkpoints de notebooks
- Configuraciones de IPython
- Outputs de notebooks (opcional)

### 🛠️ **HERRAMIENTAS DE DESARROLLO**
- IDEs (VS Code, PyCharm, Spyder)
- Archivos de swap y temporales

### 🧪 **TESTING Y COBERTURA**
- Archivos de pytest, coverage, tox
- Cache de testing

### 💻 **SISTEMA OPERATIVO**
- Archivos específicos de Windows, macOS, Linux
- Thumbnails, archivos de sistema

### 🎯 **ESPECÍFICOS DEL PROYECTO**
- Archivos de prueba temporal
- Resultados de análisis
- Backups locales

### 🤖 **HERRAMIENTAS DE ML/AI**
- MLflow, Weights & Biases
- TensorBoard logs
- DVC (Data Version Control)

## Archivos que SÍ se incluyen

El `.gitignore` está configurado para **NO ignorar** estos archivos importantes:
- `requirements.txt`
- `README.md`
- `config.py`
- Carpeta `src/`
- READMEs en subcarpetas

## Recomendaciones

### ✅ **SÍ commitear:**
- Código fuente (`.py`)
- Notebooks con outputs importantes
- Archivos de configuración base
- Documentación
- Datasets pequeños de ejemplo
- Modelos pequeños entrenados importantes

### ❌ **NO commitear:**
- Datasets grandes (>100MB)
- Entornos virtuales
- Archivos temporales
- Logs extensos
- Credenciales y API keys
- Modelos grandes entrenados
- Cache de aplicaciones

## Casos Especiales

### Si quieres incluir un archivo específicamente ignorado:
```bash
git add -f archivo_especifico.log
```

### Si quieres ignorar un archivo ya trackeado:
```bash
git rm --cached archivo.txt
```

### Para datasets grandes, considera:
- Usar Git LFS (Large File Storage)
- Almacenar en servicios cloud
- Documentar dónde obtener los datos

## Mantenimiento

Revisa y actualiza el `.gitignore` cuando:
- Agregues nuevas herramientas al proyecto
- Cambies la estructura de carpetas
- Integres nuevas librerías que generen cache
- El proyecto crezca en complejidad