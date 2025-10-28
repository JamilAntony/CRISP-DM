# src/processor.py
import pandas as pd
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from gensim.models import LdaModel
from gensim.corpora import Dictionary
import numpy as np
import logging
from tqdm import tqdm
from .utils import validar_columnas_csv, crear_resumen_datos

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
        """Cargar modelo de spaCy con manejo de errores"""
        try:
            self.nlp = spacy.load('es_core_news_sm')
            self.logger.info("✅ Modelo spaCy cargado correctamente")
        except OSError:
            self.logger.error("❌ Modelo spaCy no encontrado. Ejecuta: python -m spacy download es_core_news_sm")
            raise
    
    def cargar_datos(self, csv_path: str) -> pd.DataFrame:
        """Cargar y validar datos desde CSV"""
        self.logger.info(f"📥 Cargando datos desde: {csv_path}")
        
        # Columnas mínimas requeridas
        columnas_requeridas = [
            'article_id', 'article_title', 'article_published_at',
            'source_name', 'snapshot_title', 'snapshot_abstract'
        ]
        
        try:
            # Leer CSV
            df = pd.read_csv(csv_path)
            
            # Validar columnas
            validar_columnas_csv(df, columnas_requeridas)
            
            # Procesar fechas
            if 'snapshot_published_at' in df.columns:
                df['fecha'] = pd.to_datetime(df['snapshot_published_at'].fillna(df['article_published_at']))
            else:
                df['fecha'] = pd.to_datetime(df['article_published_at'])
            
            self.logger.info(f"✅ Datos cargados: {len(df)} registros")
            self.logger.info(f"📊 Resumen: {crear_resumen_datos(df)}")
            
            return df
            
        except Exception as e:
            self.logger.error(f"❌ Error cargando datos: {e}")
            raise
    
    def limpiar_texto(self, texto: str) -> str:
        """Limpieza y preprocesamiento de texto"""
        if pd.isna(texto) or texto == "":
            return ""
        
        try:
            doc = self.nlp(str(texto))
            tokens = [
                token.lemma_.lower() 
                for token in doc 
                if not token.is_stop 
                and token.is_alpha
                and len(token.lemma_) > 2
            ]
            return ' '.join(tokens)
        except Exception as e:
            self.logger.warning(f"Error procesando texto: {e}")
            return ""
    
    def preparar_datos(self, df: pd.DataFrame) -> pd.DataFrame:
        """Preparar dataset para análisis"""
        self.logger.info("🔧 Preparando datos...")
        
        # Crear copia para no modificar el original
        df_procesado = df.copy()
        
        # Combinar título y abstract
        df_procesado['titulo_completo'] = df_procesado['snapshot_title'].fillna(df_procesado['article_title'])
        df_procesado['abstract'] = df_procesado['snapshot_abstract'].fillna('')
        df_procesado['texto_completo'] = df_procesado['titulo_completo'] + ' ' + df_procesado['abstract']
        
        # Limpiar texto con barra de progreso
        self.logger.info("🧹 Limpiando textos...")
        df_procesado['texto_limpio'] = df_procesado['texto_completo'].progress_apply(self.limpiar_texto)
        
        # Filtrar textos muy cortos
        df_filtrado = df_procesado[df_procesado['texto_limpio'].str.len() > 30]
        
        self.logger.info(f"✅ Datos preparados: {len(df_filtrado)} noticias válidas de {len(df)} totales")
        
        return df_filtrado
    
    def entrenar_modelo_topicos(self, df: pd.DataFrame):
        """Entrenar modelo LDA para detección de tópicos"""
        self.logger.info("🤖 Entrenando modelo de tópicos LDA...")
        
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
        
        self.logger.info(f"✅ Modelo LDA entrenado. Tópicos identificados: {len(set(topicos))}")
        
        return df
    
    def analizar_tendencias_temporales(self, df: pd.DataFrame):
        """Analizar tendencias por fecha y tópico"""
        self.logger.info("📈 Analizando tendencias temporales...")
        
        df['fecha_dia'] = df['fecha'].dt.date
        df_filtrado = df[df['topico'] != -1]
        
        if len(df_filtrado) == 0:
            self.logger.warning("No hay documentos con tópicos válidos")
            return pd.DataFrame()
        
        # Agrupar por día y tópico
        tendencias = df_filtrado.groupby(['fecha_dia', 'topico']).size().reset_index(name='count')
        
        # Rellenar fechas faltantes
        fecha_min = df_filtrado['fecha_dia'].min()
        fecha_max = df_filtrado['fecha_dia'].max()
        todas_fechas = pd.date_range(fecha_min, fecha_max, freq='D').date
        
        topicos_unicos = df_filtrado['topico'].unique()
        
        # Crear combinación completa
        combinaciones = pd.MultiIndex.from_product(
            [todas_fechas, topicos_unicos], 
            names=['fecha_dia', 'topico']
        ).to_frame(index=False)
        
        # Merge y rellenar NaN
        tendencias_completo = combinaciones.merge(
            tendencias, 
            on=['fecha_dia', 'topico'], 
            how='left'
        ).fillna(0)
        
        # Calcular media móvil
        tendencias_completo = tendencias_completo.sort_values(['topico', 'fecha_dia'])
        tendencias_completo['media_movil'] = tendencias_completo.groupby('topico')['count'].transform(
            lambda x: x.rolling(window=3, min_periods=1).mean()
        )
        
        self.logger.info(f"✅ Tendencias analizadas: {len(tendencias_completo)} registros")
        
        return tendencias_completo
    
    def generar_metricas(self, df: pd.DataFrame) -> dict:
        """Generar métricas principales del análisis"""
        metricas = {
            'total_noticias': len(df),
            'fuentes_unicas': df['source_name'].nunique(),
            'rango_fechas': f"{df['fecha'].min().strftime('%Y-%m-%d')} a {df['fecha'].max().strftime('%Y-%m-%d')}",
            'dias_con_noticias': df['fecha_dia'].nunique() if 'fecha_dia' in df.columns else 0,
            'noticias_por_fuente': df['source_name'].value_counts().head(10).to_dict()
        }
        
        if 'topico' in df.columns:
            df_validos = df[df['topico'] != -1]
            if len(df_validos) > 0:
                metricas.update({
                    'topicos_identificados': df_validos['topico'].nunique(),
                    'topico_mas_comun': int(df_validos['topico'].mode()[0]),
                    'confianza_promedio': df_validos['confianza_topico'].mean(),
                    'distribucion_topicos': df_validos['topico'].value_counts().to_dict()
                })
        
        if 'category_name' in df.columns:
            metricas['categorias_unicas'] = df['category_name'].nunique()
            metricas['categoria_mas_comun'] = df['category_name'].mode()[0] if len(df) > 0 else 'N/A'
        
        return metricas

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
        
        logger.info("🎉 Procesamiento completado exitosamente!")
        
        return {
            'datos': df_con_topicos,
            'tendencias': tendencias,
            'metricas': metricas,
            'analizador': analizador
        }
        
    except Exception as e:
        logger.error(f"💥 Error en el procesamiento: {e}")
        raise