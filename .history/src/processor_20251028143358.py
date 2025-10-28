# src/processor.py
import pandas as pd
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from gensim.models import LdaModel
from gensim.corpora import Dictionary
import numpy as np
import logging
from tqdm import tqdm
import sys
import os

# Configurar tqdm para pandas
tqdm.pandas()

class AnalizadorNoticias:
    def __init__(self, num_topics=6):
        self.logger = logging.getLogger(__name__)
        self.num_topics = num_topics
        self.nlp = None
        self.vectorizer = TfidfVectorizer(max_features=2000)
        self.modelo_lda = None
        self.dictionary = None
        
        self._cargar_modelo_spacy()
    
    def _cargar_modelo_spacy(self):
        """Cargar modelo de spaCy con manejo de errores mejorado"""
        try:
            self.nlp = spacy.load('es_core_news_sm')
            self.logger.info("Modelo spaCy cargado correctamente")
        except OSError:
            self.logger.error("Modelo spaCy no encontrado. Ejecuta: python -m spacy download es_core_news_sm")
            # Intentar cargar modelo básico en español
            try:
                self.nlp = spacy.blank('es')
                self.logger.info("Usando modelo básico de español (sin lematización)")
            except:
                self.logger.error("No se pudo cargar ningún modelo de spaCy")
                raise
    
    def cargar_datos(self, csv_path: str) -> pd.DataFrame:
        """Cargar y validar datos desde CSV específico del dataset de noticias peruanas"""
        self.logger.info(f"Cargando datos desde: {csv_path}")
        
        # Columnas específicas del dataset real
        columnas_requeridas = [
            'article_id', 'article_title', 'article_published_at',
            'source_name', 'snapshot_title', 'snapshot_abstract',
            'category_name', 'article_tags'
        ]
        
        try:
            # Cargar CSV con encoding UTF-8
            df = pd.read_csv(csv_path, encoding='utf-8')
            self.logger.info(f"Datos cargados: {len(df)} registros")
            
            # Validar columnas mínimas
            columnas_faltantes = [col for col in columnas_requeridas if col not in df.columns]
            if columnas_faltantes:
                self.logger.error(f"Columnas faltantes: {columnas_faltantes}")
                raise ValueError(f"El CSV debe contener las columnas: {columnas_requeridas}")
            
            # Mostrar información del dataset
            self.logger.info(f"Columnas disponibles: {list(df.columns)}")
            self.logger.info(f"Fuentes únicas: {df['source_name'].nunique()}")
            self.logger.info(f"Categorías únicas: {df['category_name'].nunique() if 'category_name' in df.columns else 'N/A'}")
            
            # Filtrar registros con contenido válido
            df_filtrado = df.dropna(subset=['snapshot_title', 'snapshot_abstract'])
            df_filtrado = df_filtrado[
                (df_filtrado['snapshot_title'].str.len() > 10) &
                (df_filtrado['snapshot_abstract'].str.len() > 20)
            ]
            
            self.logger.info(f"Registros válidos después del filtrado: {len(df_filtrado)}")
            
            return df_filtrado
            
        except Exception as e:
            self.logger.error(f"Error al cargar datos: {e}")
            raise
        
        try:
            # Leer CSV con manejo robusto de errores y encoding
            df = None
            encodings = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
            
            for encoding in encodings:
                try:
                    self.logger.info(f"Intentando cargar con encoding: {encoding}")
                    df = pd.read_csv(
                        csv_path, 
                        encoding=encoding,
                        on_bad_lines='skip',  # Saltar líneas problemáticas
                        quotechar='"',
                        escapechar='\\',
                        engine='python'  # Motor más robusto
                    )
                    self.logger.info(f"CSV cargado exitosamente con encoding: {encoding}")
                    break
                except (UnicodeDecodeError, pd.errors.ParserError) as e:
                    self.logger.warning(f"Error con encoding {encoding}: {e}")
                    continue
            
            if df is None:
                raise ValueError("No se pudo cargar el CSV con ningún encoding disponible")
            
            self.logger.info(f"Forma del dataset: {df.shape}")
            self.logger.info(f"Columnas disponibles: {list(df.columns)}")
            
            # Validar columnas
            columnas_faltantes = [col for col in columnas_requeridas if col not in df.columns]
            if columnas_faltantes:
                self.logger.warning(f"Columnas faltantes: {columnas_faltantes}. Continuando con columnas disponibles.")
                # Verificar si tenemos columnas mínimas para continuar
                columnas_criticas = ['article_title', 'source_name']
                columnas_criticas_faltantes = [col for col in columnas_criticas if col not in df.columns]
                if columnas_criticas_faltantes:
                    raise ValueError(f"Faltan columnas críticas: {columnas_criticas_faltantes}")
            
            # Procesar fechas con manejo de errores
            try:
                if 'snapshot_published_at' in df.columns:
                    df['fecha'] = pd.to_datetime(df['snapshot_published_at'].fillna(df.get('article_published_at', pd.NaT)), errors='coerce')
                elif 'article_published_at' in df.columns:
                    df['fecha'] = pd.to_datetime(df['article_published_at'], errors='coerce')
                else:
                    # Si no hay columnas de fecha, usar fecha actual
                    df['fecha'] = pd.Timestamp.now()
                    self.logger.warning("No se encontraron columnas de fecha. Usando fecha actual.")
            except Exception as e:
                self.logger.warning(f"Error procesando fechas: {e}. Usando fecha actual.")
                df['fecha'] = pd.Timestamp.now()
            
            # Filtrar filas sin fechas válidas
            filas_sin_fecha = df['fecha'].isna().sum()
            if filas_sin_fecha > 0:
                self.logger.warning(f"Se encontraron {filas_sin_fecha} filas sin fecha válida. Se mantendrán con fecha actual.")
                df['fecha'] = df['fecha'].fillna(pd.Timestamp.now())
            
            self.logger.info(f"Datos cargados exitosamente: {len(df)} registros")
            
            return df
            
        except Exception as e:
            self.logger.error(f"Error cargando datos: {e}")
            raise
    
    def limpiar_texto(self, texto: str) -> str:
        """Limpieza y preprocesamiento de texto"""
        if pd.isna(texto) or texto == "":
            return ""
        
        try:
            # Si no tenemos modelo de spaCy con capacidades completas, usar método básico
            if self.nlp is None or self.nlp.vocab.length == 0:
                # Método básico sin spaCy
                import re
                texto = str(texto).lower()
                # Limpiar caracteres especiales pero mantener espacios
                texto = re.sub(r'[^\w\s]', ' ', texto)
                # Normalizar espacios
                texto = re.sub(r'\s+', ' ', texto).strip()
                tokens = texto.split()
                # Lista básica y REDUCIDA de stopwords en español
                stopwords = {'de', 'la', 'que', 'el', 'en', 'y', 'a', 'del', 'se', 'por', 'un', 'para', 'con', 'no', 'una', 'su', 'al', 'lo', 'más', 'pero', 'le', 'ya', 'o', 'muy', 'sin', 'sobre', 'también', 'todo', 'hasta', 'hay', 'donde', 'desde', 'todos', 'uno', 'otros', 'ante'}
                # Filtrar tokens pero ser menos agresivo
                tokens_filtrados = [token for token in tokens if token not in stopwords and len(token) > 1]
                
                # Si no quedan tokens después del filtro, devolver los tokens originales sin stopwords básicas
                if not tokens_filtrados:
                    stopwords_basicas = {'de', 'la', 'el', 'en', 'y', 'a', 'del', 'se', 'por', 'un', 'para', 'con', 'no', 'una', 'su', 'al', 'lo'}
                    tokens_filtrados = [token for token in tokens if token not in stopwords_basicas and len(token) > 1]
                
                # Si aún no hay tokens, devolver el texto original limpio
                if not tokens_filtrados:
                    return ' '.join(tokens)
                
                return ' '.join(tokens_filtrados)
            else:
                # Método con spaCy
                doc = self.nlp(str(texto))
                tokens = [
                    token.lemma_.lower() 
                    for token in doc 
                    if not token.is_stop 
                    and token.is_alpha
                    and len(token.lemma_) > 1
                ]
                # Si no quedan tokens, usar tokens sin filtrar tanto
                if not tokens:
                    tokens = [
                        token.text.lower() 
                        for token in doc 
                        if token.is_alpha and len(token.text) > 1
                    ]
                return ' '.join(tokens)
        except Exception as e:
            self.logger.warning(f"Error procesando texto: {e}")
            # Fallback básico que siempre devuelve algo
            import re
            texto = str(texto).lower()
            texto = re.sub(r'[^\w\s]', ' ', texto)
            texto = re.sub(r'\s+', ' ', texto).strip()
            return texto
    
    # ... (el resto de los métodos se mantienen igual, solo quitar emojis de los logs)
    
    def preparar_datos(self, df: pd.DataFrame) -> pd.DataFrame:
        """Preparar dataset para análisis"""
        self.logger.info("Preparando datos...")
        
        # Crear copia para no modificar el original
        df_procesado = df.copy()
        
        # Verificar y crear columnas necesarias con manejo robusto
        if 'snapshot_title' not in df_procesado.columns:
            df_procesado['snapshot_title'] = ''
        if 'article_title' not in df_procesado.columns:
            df_procesado['article_title'] = ''
        if 'snapshot_abstract' not in df_procesado.columns:
            df_procesado['snapshot_abstract'] = ''
        
        # Combinar título y abstract con manejo de valores nulos
        df_procesado['titulo_completo'] = (
            df_procesado['snapshot_title'].fillna('') + ' ' + 
            df_procesado['article_title'].fillna('')
        ).str.strip()
        
        # Si no hay título, usar el article_title
        mask_sin_titulo = df_procesado['titulo_completo'].str.len() == 0
        df_procesado.loc[mask_sin_titulo, 'titulo_completo'] = df_procesado.loc[mask_sin_titulo, 'article_title'].fillna('Sin título')
        
        df_procesado['abstract'] = df_procesado['snapshot_abstract'].fillna('')
        df_procesado['texto_completo'] = (
            df_procesado['titulo_completo'] + ' ' + df_procesado['abstract']
        ).str.strip()
        
        # Limpiar texto con barra de progreso
        self.logger.info("Limpiando textos...")
        df_procesado['texto_limpio'] = df_procesado['texto_completo'].progress_apply(self.limpiar_texto)
        
        # Filtrar textos muy cortos o vacíos - criterios más flexibles
        df_filtrado = df_procesado[
            (df_procesado['texto_limpio'].str.len() > 5) & 
            (df_procesado['texto_limpio'] != '') &
            (df_procesado['titulo_completo'] != '') &
            (df_procesado['titulo_completo'] != 'Sin título')
        ]
        
        # Si aún no hay datos, ser más flexible
        if len(df_filtrado) == 0:
            self.logger.warning("Filtro inicial muy estricto, relajando criterios...")
            df_filtrado = df_procesado[
                (df_procesado['texto_limpio'].str.len() > 0) & 
                (df_procesado['texto_limpio'] != '')
            ]
        
        if len(df_filtrado) == 0:
            self.logger.error("No hay datos válidos después del filtrado")
            raise ValueError("No se encontraron textos válidos para procesar")
        
        self.logger.info(f"Datos preparados: {len(df_filtrado)} noticias válidas de {len(df)} totales")
        
        return df_filtrado
    
    def entrenar_modelo_topicos(self, df: pd.DataFrame):
        """Entrenar modelo LDA para detección de tópicos"""
        self.logger.info("Entrenando modelo de tópicos LDA...")
        
        textos = df['texto_limpio'].tolist()
        tokens = [texto.split() for texto in textos if len(texto.split()) > 5]
        
        if len(tokens) < self.num_topics:
            self.logger.warning("No hay suficientes documentos para entrenar el modelo")
            df['topico'] = 0
            df['confianza_topico'] = 1.0
            return df
        
        # Crear diccionario y corpus
        self.dictionary = Dictionary(tokens)
        self.dictionary.filter_extremes(no_below=2, no_above=0.8)
        corpus = [self.dictionary.doc2bow(token) for token in tokens]
        
        if len(corpus) < self.num_topics:
            self.logger.warning("Corpus demasiado pequeño")
            df['topico'] = 0
            df['confianza_topico'] = 1.0
            return df
        
        # Entrenar modelo LDA
        self.modelo_lda = LdaModel(
            corpus=corpus,
            id2word=self.dictionary,
            num_topics=self.num_topics,
            random_state=42,
            passes=15,
            alpha='auto',
            per_word_topics=True
        )
        
        # Asignar tópicos a todos los documentos
        topicos = []
        confianzas = []
        
        for texto in df['texto_limpio']:
            if len(texto.split()) > 5:
                tokens_doc = texto.split()
                corpus_doc = self.dictionary.doc2bow(tokens_doc)
                topic_doc = self.modelo_lda.get_document_topics(corpus_doc)
                if topic_doc:
                    top_topic, top_conf = max(topic_doc, key=lambda x: x[1])
                    topicos.append(top_topic)
                    confianzas.append(top_conf)
                else:
                    topicos.append(-1)
                    confianzas.append(0.0)
            else:
                topicos.append(-1)
                confianzas.append(0.0)
        
        df['topico'] = topicos
        df['confianza_topico'] = confianzas
        
        self.logger.info(f"Modelo LDA entrenado. Tópicos identificados: {len(set(topicos))}")
        
        return df
    
    def analizar_tendencias_temporales(self, df: pd.DataFrame) -> pd.DataFrame:
        """Analizar tendencias temporales de los tópicos"""
        self.logger.info("Analizando tendencias temporales...")
        
        if 'topico' not in df.columns or 'fecha' not in df.columns:
            self.logger.warning("No se pueden analizar tendencias sin datos de tópicos o fechas")
            return pd.DataFrame()
        
        try:
            # Crear agregaciones por día y tópico
            df['fecha_dia'] = df['fecha'].dt.date
            
            tendencias = df.groupby(['fecha_dia', 'topico']).size().reset_index(name='frecuencia')
            
            # Calcular media móvil por tópico
            tendencias_finales = []
            for topico in tendencias['topico'].unique():
                if topico == -1:  # Saltar tópicos no asignados
                    continue
                    
                datos_topico = tendencias[tendencias['topico'] == topico].copy()
                datos_topico = datos_topico.sort_values('fecha_dia')
                datos_topico['media_movil'] = datos_topico['frecuencia'].rolling(window=3, min_periods=1).mean()
                
                tendencias_finales.append(datos_topico)
            
            if tendencias_finales:
                resultado = pd.concat(tendencias_finales, ignore_index=True)
                resultado['fecha_dia'] = pd.to_datetime(resultado['fecha_dia'])
            else:
                resultado = pd.DataFrame()
            
            self.logger.info(f"Tendencias calculadas para {len(resultado)} puntos de datos")
            return resultado
            
        except Exception as e:
            self.logger.error(f"Error calculando tendencias: {e}")
            return pd.DataFrame()
    
    def generar_metricas(self, df: pd.DataFrame) -> dict:
        """Generar métricas del análisis"""
        self.logger.info("Generando métricas...")
        
        metricas = {}
        
        try:
            # Métricas básicas
            metricas['total_noticias'] = len(df)
            metricas['fuentes_unicas'] = df['source_name'].nunique() if 'source_name' in df.columns else 0
            
            # Métricas de fechas
            if 'fecha' in df.columns:
                fechas_unicas = df['fecha'].dt.date.nunique()
                metricas['dias_con_noticias'] = fechas_unicas
                metricas['fecha_inicio'] = df['fecha'].min().strftime('%Y-%m-%d') if not df['fecha'].isna().all() else 'N/A'
                metricas['fecha_fin'] = df['fecha'].max().strftime('%Y-%m-%d') if not df['fecha'].isna().all() else 'N/A'
            else:
                metricas['dias_con_noticias'] = 0
                metricas['fecha_inicio'] = 'N/A'
                metricas['fecha_fin'] = 'N/A'
            
            # Métricas de tópicos
            if 'topico' in df.columns:
                topicos_validos = df[df['topico'] != -1]['topico'].nunique()
                metricas['topicos_identificados'] = topicos_validos
                
                # Distribución de tópicos
                distribucion_topicos = df[df['topico'] != -1]['topico'].value_counts().to_dict()
                metricas['distribucion_topicos'] = distribucion_topicos
            else:
                metricas['topicos_identificados'] = 0
                metricas['distribucion_topicos'] = {}
            
            # Distribución por fuente
            if 'source_name' in df.columns:
                noticias_por_fuente = df['source_name'].value_counts().to_dict()
                metricas['noticias_por_fuente'] = noticias_por_fuente
            else:
                metricas['noticias_por_fuente'] = {}
            
            # Métricas de calidad del texto
            if 'texto_limpio' in df.columns:
                longitudes = df['texto_limpio'].str.len()
                metricas['longitud_promedio_texto'] = float(longitudes.mean())
                metricas['longitud_mediana_texto'] = float(longitudes.median())
            
            self.logger.info("Métricas generadas exitosamente")
            return metricas
            
        except Exception as e:
            self.logger.error(f"Error generando métricas: {e}")
            return {
                'total_noticias': 0,
                'fuentes_unicas': 0,
                'dias_con_noticias': 0,
                'topicos_identificados': 0
            }

    # ... (mantener el resto de métodos sin emojis en los logs)

def procesar_csv_completo(csv_path: str, num_topics: int = 6):
    """Función principal para procesar el CSV completo"""
    from .utils import setup_logging
    logger = setup_logging()
    
    try:
        analizador = AnalizadorNoticias(num_topics=num_topics)
        
        # Ejecutar pipeline completo
        df = analizador.cargar_datos(csv_path)
        df_procesado = analizador.preparar_datos(df)
        df_con_topicos = analizador.entrenar_modelo_topicos(df_procesado)
        tendencias = analizador.analizar_tendencias_temporales(df_con_topicos)
        metricas = analizador.generar_metricas(df_con_topicos)
        
        logger.info("Procesamiento completado exitosamente!")
        
        return {
            'datos': df_con_topicos,
            'tendencias': tendencias,
            'metricas': metricas,
            'analizador': analizador
        }
        
    except Exception as e:
        logger.error(f"Error en el procesamiento: {e}")
        raise