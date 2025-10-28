# install_models.py
import subprocess
import sys
import os

def install_spacy_model():
    """Instalar modelo de spaCy automáticamente"""
    print("Instalando modelo de spaCy para español...")
    
    try:
        # Intentar descargar el modelo
        subprocess.check_call([sys.executable, "-m", "spacy", "download", "es_core_news_sm"])
        print("Modelo instalado correctamente!")
        return True
    except subprocess.CalledProcessError:
        print("Error al instalar el modelo. Intentando método alternativo...")
        try:
            # Método alternativo
            subprocess.check_call([sys.executable, "-m", "pip", "install", 
                                 "https://github.com/explosion/spacy-models/releases/download/es_core_news_sm-3.7.0/es_core_news_sm-3.7.0-py3-none-any.whl"])
            print("Modelo instalado correctamente con método alternativo!")
            return True
        except:
            print("No se pudo instalar el modelo. El sistema usará procesamiento básico.")
            return False

if __name__ == "__main__":
    install_spacy_model()