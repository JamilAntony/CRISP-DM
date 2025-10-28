#!/usr/bin/env python3
# run_analysis.py
import argparse
import sys
import os
from datetime import datetime

# Agregar el directorio src al path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from processor import procesar_csv_completo
from utils import setup_logging, guardar_resultados

def main():
    """Script principal para ejecución por línea de comandos"""
    parser = argparse.ArgumentParser(description='Analizador de Noticias CRISP-DM')
    parser.add_argument('csv_path', help='Ruta al archivo CSV de noticias')
    parser.add_argument('--topics', '-t', type=int, default=6, 
                       help='Número de tópicos a identificar (default: 6)')
    parser.add_argument('--output', '-o', default='resultados',
                       help='Directorio de salida para resultados (default: resultados)')
    
    args = parser.parse_args()
    
    # Configurar logging
    logger = setup_logging()
    
    print("🎯 ANALIZADOR DE NOTICIAS - CRISP-DM")
    print("=" * 50)
    
    if not os.path.exists(args.csv_path):
        print(f"❌ Error: El archivo {args.csv_path} no existe")
        sys.exit(1)
    
    try:
        # Procesar el CSV
        resultado = procesar_csv_completo(args.csv_path, args.topics)
        
        datos = resultado['datos']
        tendencias = resultado['tendencias']
        metricas = resultado['metricas']
        
        print("\n✅ PROCESAMIENTO COMPLETADO")
        print("=" * 50)
        
        # Mostrar métricas principales
        print(f"📊 Total noticias procesadas: {metricas['total_noticias']}")
        print(f"🏢 Fuentes únicas: {metricas['fuentes_unicas']}")
        print(f"📈 Tópicos identificados: {metricas.get('topicos_identificados', 'N/A')}")
        print(f"📅 Rango de fechas: {metricas['rango_fechas']}")
        print(f"📆 Días con noticias: {metricas['dias_con_noticias']}")
        
        if 'confianza_promedio' in metricas:
            print(f"🎯 Confianza promedio: {metricas['confianza_promedio']:.2%}")
        
        # Guardar resultados
        print(f"\n💾 Guardando resultados en: {args.output}")
        
        ruta_datos = guardar_resultados(datos, 'noticias_procesadas', args.output)
        ruta_tendencias = guardar_resultados(tendencias, 'tendencias', args.output)
        
        print(f"   📄 Datos procesados: {ruta_datos}")
        print(f"   📈 Tendencias: {ruta_tendencias}")
        
        # Top fuentes
        print(f"\n📰 Top 5 fuentes:")
        for fuente, cantidad in list(metricas['noticias_por_fuente'].items())[:5]:
            print(f"   • {fuente}: {cantidad} noticias")
        
        print(f"\n🎯 Para ver el dashboard interactivo ejecuta:")
        print("   streamlit run src/dashboard.py")
        
        print(f"\n📖 Revisa el log completo en: analisis.log")
        
    except Exception as e:
        print(f"❌ Error durante el procesamiento: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()