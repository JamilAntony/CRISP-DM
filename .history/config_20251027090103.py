# config.py
import os
from pathlib import Path

# Configuración de paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
SRC_DIR = PROJECT_ROOT / "src"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

# Configuración de modelos
SPACY_MODEL = "es_core_news_sm"
NUM_TOPICS_DEFAULT = 6
MAX_FEATURES_TFIDF = 2000

# Configuración de procesamiento
MIN_TEXT_LENGTH = 30
STOPWORDS_LANGUAGE = 'spanish'

# Crear directorios si no existen
for directory in [DATA_DIR, NOTEBOOKS_DIR]:
    directory.mkdir(exist_ok=True)