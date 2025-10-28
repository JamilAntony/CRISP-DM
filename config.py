# config.py
import os
import platform
from pathlib import Path

# Detectar sistema operativo
SYSTEM_OS = platform.system().lower()
IS_LINUX = SYSTEM_OS == 'linux'
IS_WINDOWS = SYSTEM_OS == 'windows'
IS_MACOS = SYSTEM_OS == 'darwin'

# Configuración de paths (compatible con todos los OS)
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
SRC_DIR = PROJECT_ROOT / "src"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"
RESULTS_DIR = PROJECT_ROOT / "resultados"
LOGS_DIR = PROJECT_ROOT / "logs"

# Configuración específica para Linux
if IS_LINUX:
    # Cargar variables de entorno específicas de Linux si existen
    ENV_FILE = PROJECT_ROOT / ".env_fedora"
    if ENV_FILE.exists():
        # Leer configuración personalizada para Linux
        pass

# Configuración de modelos
SPACY_MODEL = "es_core_news_sm"
NUM_TOPICS_DEFAULT = 6
MAX_FEATURES_TFIDF = 2000

# Configuración de procesamiento
MIN_TEXT_LENGTH = 30
STOPWORDS_LANGUAGE = 'spanish'

# Configuración de encoding (importante para Linux)
DEFAULT_ENCODING = 'utf-8'
CSV_ENCODING = 'utf-8'

# Configuración de logging
LOG_FORMAT = '%(asctime)s - %(levelname)s - %(message)s'
LOG_LEVEL = 'INFO'

# Configuración de Streamlit
STREAMLIT_PORT = 8501
STREAMLIT_HOST = 'localhost'

# Crear directorios si no existen
for directory in [DATA_DIR, NOTEBOOKS_DIR, RESULTS_DIR, LOGS_DIR]:
    directory.mkdir(exist_ok=True)

# Configuración específica del sistema
if IS_LINUX:
    # Optimizaciones para Linux
    PARALLEL_JOBS = os.cpu_count() or 4
    MEMORY_LIMIT_GB = 8
elif IS_WINDOWS:
    # Configuración para Windows
    PARALLEL_JOBS = min(os.cpu_count() or 4, 4)  # Limitar en Windows
    MEMORY_LIMIT_GB = 4
elif IS_MACOS:
    # Configuración para macOS
    PARALLEL_JOBS = os.cpu_count() or 4
    MEMORY_LIMIT_GB = 8
else:
    # Configuración por defecto
    PARALLEL_JOBS = 4
    MEMORY_LIMIT_GB = 4

# Paths de ejecutables (útil para scripts)
PYTHON_EXECUTABLE = 'python3' if not IS_WINDOWS else 'python'
PIP_EXECUTABLE = 'pip3' if not IS_WINDOWS else 'pip'