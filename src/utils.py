# src/utils.py
import pandas as pd
import logging
from datetime import datetime
import sys
import os

# Configurar logging sin emojis para Windows
def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('analisis.log', encoding='utf-8')  # UTF-8 para el archivo
        ]
    )
    return logging.getLogger(__name__)

# Utilidades para manejo de datos
def validar_columnas_csv(df, columnas_requeridas):
    """Validar que el DataFrame tenga las columnas requeridas"""
    columnas_faltantes = [col for col in columnas_requeridas if col not in df.columns]
    if columnas_faltantes:
        raise ValueError(f"Columnas faltantes en el CSV: {columnas_faltantes}")
    return True

def crear_resumen_datos(df):
    """Crear resumen estadístico de los datos"""
    resumen = {
        'total_registros': len(df),
        'columnas': list(df.columns),
        'rango_fechas': {
            'min': df['fecha'].min() if 'fecha' in df.columns else 'N/A',
            'max': df['fecha'].max() if 'fecha' in df.columns else 'N/A'
        },
        'fuentes_unicas': df['source_name'].nunique() if 'source_name' in df.columns else 0,
        'valores_nulos_por_columna': df.isnull().sum().to_dict()
    }
    return resumen

def guardar_resultados(df, nombre_archivo, directorio="resultados"):
    """Guardar DataFrame como CSV"""
    if not os.path.exists(directorio):
        os.makedirs(directorio)
    
    ruta_completa = os.path.join(directorio, f"{nombre_archivo}_{datetime.now().strftime('%Y%m%d_%H%M')}.csv")
    df.to_csv(ruta_completa, index=False, encoding='utf-8')
    return ruta_completa