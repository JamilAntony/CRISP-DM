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
            self.logger.info(f"Datos cargados: {len(df)} registros, {len(df.columns)} columnas")
            
            # Validar columnas mínimas
            columnas_faltantes = [col for col in columnas_requeridas if col not in df.columns]
            if columnas_faltantes:
                self.logger.error(f"Columnas faltantes: {columnas_faltantes}")
                raise ValueError(f"El CSV debe contener las columnas: {columnas_requeridas}")
            
            # Mostrar información del dataset
            self.logger.info(f"Fuentes únicas: {df['source_name'].nunique()}")
            if 'category_name' in df.columns:
                self.logger.info(f"Categorías únicas: {df['category_name'].nunique()}")
            
            # CREAR COLUMNA FECHA ANTES DEL FILTRADO
            self.logger.info("Procesando fechas...")
            if 'article_published_at' in df.columns:
                df['fecha'] = pd.to_datetime(df['article_published_at'], errors='coerce')
            elif 'snapshot_published_at' in df.columns:
                df['fecha'] = pd.to_datetime(df['snapshot_published_at'], errors='coerce')
            else:
                df['fecha'] = pd.Timestamp.now()
                self.logger.warning("No se encontraron columnas de fecha válidas. Usando fecha actual.")
            
            # Rellenar fechas nulas con fecha actual
            fechas_nulas = df['fecha'].isna().sum()
            if fechas_nulas > 0:
                self.logger.info(f"Rellenando {fechas_nulas} fechas nulas con fecha actual")
                df['fecha'] = df['fecha'].fillna(pd.Timestamp.now())
            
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
        """Preparar dataset específico de noticias peruanas para análisis"""
        self.logger.info("Preparando datos del dataset de noticias...")
        
        # Crear copia para no modificar el original
        df_procesado = df.copy()
        
        # Usar las columnas específicas del dataset
        df_procesado['titulo_completo'] = df_procesado['snapshot_title'].fillna(
            df_procesado['article_title'].fillna('Sin título')
        )
        
        df_procesado['abstract'] = df_procesado['snapshot_abstract'].fillna('')
        
        # Combinar título y abstract para crear texto completo
        df_procesado['texto_completo'] = (
            df_procesado['titulo_completo'] + '. ' + df_procesado['abstract']
        ).str.strip()
        
        # Agregar tags si están disponibles para enriquecer el análisis
        if 'article_tags' in df_procesado.columns:
            df_procesado['tags'] = df_procesado['article_tags'].fillna('')
            df_procesado['texto_completo'] = (
                df_procesado['texto_completo'] + '. ' + df_procesado['tags']
            ).str.strip()
        
        # Limpiar texto con barra de progreso
        self.logger.info("Limpiando textos...")
        df_procesado['texto_limpio'] = df_procesado['texto_completo'].progress_apply(self.limpiar_texto)
        
        # Filtrar textos válidos (criterios adaptados al dataset real)
        df_filtrado = df_procesado[
            (df_procesado['texto_limpio'].str.len() > 20) & 
            (df_procesado['texto_limpio'] != '') &
            (df_procesado['titulo_completo'] != 'Sin título') &
            (df_procesado['abstract'].str.len() > 10)
        ]
        
        if len(df_filtrado) == 0:
            self.logger.warning("No quedan registros después del filtrado. Relajando criterios...")
            # Criterios más relajados
            df_filtrado = df_procesado[
                (df_procesado['texto_limpio'].str.len() > 5) & 
                (df_procesado['texto_limpio'] != '')
            ]
        
        self.logger.info(f"Datos preparados: {len(df_filtrado)} registros válidos de {len(df_procesado)} originales")
        
        # Información adicional sobre las fuentes y categorías
        if 'source_name' in df_filtrado.columns:
            fuentes = df_filtrado['source_name'].value_counts()
            self.logger.info(f"Distribución por fuentes: {dict(fuentes.head())}")
        
        if 'category_name' in df_filtrado.columns:
            categorias = df_filtrado['category_name'].value_counts()
            self.logger.info(f"Distribución por categorías: {dict(categorias.head())}")
        
        # Verificar que la columna fecha se mantenga
        if 'fecha' not in df_filtrado.columns:
            self.logger.warning("Columna 'fecha' perdida durante el procesamiento. Recreando...")
            df_filtrado['fecha'] = pd.Timestamp.now()
        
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
        
        # Generar nombres descriptivos para los tópicos
        nombres_topicos = self._generar_nombres_topicos()
        df['nombre_topico'] = df['topico'].map(nombres_topicos).fillna('Sin clasificar')
        
        # Mostrar información de los tópicos identificados
        self._mostrar_resumen_topicos(nombres_topicos)
        
        return df
    
    def _generar_nombres_topicos(self) -> dict:
        """Generar nombres descriptivos para los tópicos basados en palabras clave"""
        nombres_topicos = {}
        
        if not hasattr(self, 'modelo_lda') or not self.modelo_lda:
            return nombres_topicos
        
        # Mapeo de palabras clave a categorías temáticas
        categorias_tematicas = {
            'multimedia': ['fotos', 'videos', 'imagenes', 'audios', 'interactivos', 'infografias', 'resumenes'],
            'politica': ['presidente', 'gobierno', 'congreso', 'ministro', 'politica', 'elecciones', 'estado'],
            'economia': ['economia', 'banco', 'dolar', 'inflacion', 'mercado', 'comercio', 'empresa', 'negocio'],
            'deportes': ['futbol', 'deportes', 'seleccion', 'liga', 'jugador', 'gol', 'equipo', 'campeonato'],
            'tecnologia': ['tecnologia', 'internet', 'digital', 'app', 'software', 'ciencia', 'innovacion'],
            'salud': ['salud', 'hospital', 'medicina', 'covid', 'vacuna', 'enfermedad', 'medico'],
            'educacion': ['universidad', 'educacion', 'estudiante', 'colegio', 'escuela', 'profesor'],
            'internacional': ['mundo', 'internacional', 'pais', 'global', 'extranjero', 'embajada'],
            'sociedad': ['sociedad', 'familia', 'social', 'comunidad', 'gente', 'publico'],
            'medios': ['noticias', 'periodismo', 'medios', 'television', 'radio', 'prensa'],
            'cultura': ['cultura', 'arte', 'festival', 'musica', 'libro', 'teatro'],
            'seguridad': ['policia', 'delito', 'seguridad', 'crimen', 'justicia', 'ley']
        }
        
        try:
            for topico_id in range(self.num_topics):
                # Obtener palabras más importantes del tópico
                palabras_topico = self.modelo_lda.show_topic(topico_id, 10)
                palabras = [palabra for palabra, peso in palabras_topico]
                
                # Buscar la categoría que mejor coincida
                mejor_categoria = 'General'
                max_coincidencias = 0
                
                for categoria, palabras_clave in categorias_tematicas.items():
                    coincidencias = len(set(palabras) & set(palabras_clave))
                    if coincidencias > max_coincidencias:
                        max_coincidencias = coincidencias
                        mejor_categoria = categoria.title()
                
                # Si no hay coincidencias claras, usar las palabras más relevantes
                if max_coincidencias == 0:
                    palabras_principales = [palabra for palabra, peso in palabras_topico[:3]]
                    mejor_categoria = f"Tema_{' '.join(palabras_principales[:2]).title()}"
                
                # Agregar información adicional si es útil
                if mejor_categoria == 'General':
                    palabra_principal = palabras_topico[0][0]
                    if palabra_principal in ['peru', 'perú', 'lima']:
                        mejor_categoria = 'Nacional'
                    elif palabra_principal in ['trump', 'estados', 'eeuu']:
                        mejor_categoria = 'Internacional'
                
                nombres_topicos[topico_id] = mejor_categoria
                
        except Exception as e:
            self.logger.warning(f"Error generando nombres de tópicos: {e}")
            # Fallback a nombres genéricos
            for i in range(self.num_topics):
                nombres_topicos[i] = f"Tópico {i+1}"
        
        # Agregar -1 para noticias sin clasificar
        nombres_topicos[-1] = "Sin clasificar"
        
        return nombres_topicos
    
    def _mostrar_resumen_topicos(self, nombres_topicos: dict):
        """Mostrar resumen de los tópicos identificados"""
        self.logger.info("=== TÓPICOS IDENTIFICADOS ===")
        
        if not hasattr(self, 'modelo_lda') or not self.modelo_lda:
            return
        
        try:
            for topico_id in range(self.num_topics):
                if topico_id in nombres_topicos:
                    nombre = nombres_topicos[topico_id]
                    palabras_topico = self.modelo_lda.show_topic(topico_id, 5)
                    palabras_str = ", ".join([f"{palabra}({peso:.3f})" for palabra, peso in palabras_topico])
                    self.logger.info(f"Tópico {topico_id} - {nombre}: {palabras_str}")
        
        except Exception as e:
            self.logger.warning(f"Error mostrando resumen de tópicos: {e}")
    
    def get_nombre_topico(self, topico_id: int) -> str:
        """Obtener el nombre descriptivo de un tópico"""
        if hasattr(self, '_nombres_topicos'):
            return self._nombres_topicos.get(topico_id, f"Tópico {topico_id}")
        return f"Tópico {topico_id}"
    
    def analizar_tendencias_temporales(self, df: pd.DataFrame) -> pd.DataFrame:
        """Analizar tendencias temporales de tópicos con métricas avanzadas"""
        self.logger.info("Analizando tendencias temporales...")
        
        # Verificación robusta de columnas necesarias
        if 'topico' not in df.columns:
            self.logger.warning("No se pueden analizar tendencias sin datos de tópicos")
            return pd.DataFrame()
            
        if 'fecha' not in df.columns:
            self.logger.warning("Columna 'fecha' no encontrada. Creando columna de fecha...")
            df['fecha'] = pd.Timestamp.now()
        
        try:
            # Asegurar que la columna fecha sea datetime
            if 'fecha' in df.columns and not pd.api.types.is_datetime64_any_dtype(df['fecha']):
                self.logger.info("Convirtiendo columna fecha a datetime...")
                df['fecha'] = pd.to_datetime(df['fecha'], errors='coerce')
                # Rellenar fechas que no se pudieron convertir
                df['fecha'] = df['fecha'].fillna(pd.Timestamp.now())
            
            # Crear agregaciones por día y tópico
            df['fecha_dia'] = df['fecha'].dt.date
            df['fecha_hora'] = df['fecha'].dt.hour
            df['dia_semana'] = df['fecha'].dt.day_name()
            
            # Tendencias diarias básicas
            tendencias_diarias = df.groupby(['fecha_dia', 'topico']).agg({
                'article_id': 'count',
                'confianza_topico': ['mean', 'std'] if 'confianza_topico' in df.columns else 'count'
            }).reset_index()
            
            # Aplanar nombres de columnas
            if 'confianza_topico' in df.columns:
                tendencias_diarias.columns = ['fecha_dia', 'topico', 'frecuencia', 'confianza_promedio', 'confianza_std']
            else:
                tendencias_diarias.columns = ['fecha_dia', 'topico', 'frecuencia']
            
            # Tendencias por hora del día (para análisis de patrones)
            tendencias_horarias = df.groupby(['fecha_hora', 'topico']).size().reset_index(name='frecuencia_hora')
            
            # Tendencias por día de la semana
            tendencias_semanales = df.groupby(['dia_semana', 'topico']).size().reset_index(name='frecuencia_semana')
            
            # Calcular métricas avanzadas por tópico
            tendencias_finales = []
            
            for topico in tendencias_diarias['topico'].unique():
                if topico == -1:  # Saltar tópicos no asignados
                    continue
                    
                datos_topico = tendencias_diarias[tendencias_diarias['topico'] == topico].copy()
                datos_topico = datos_topico.sort_values('fecha_dia')
                
                # Media móvil y tendencias
                datos_topico['media_movil_3d'] = datos_topico['frecuencia'].rolling(window=3, min_periods=1).mean()
                datos_topico['media_movil_7d'] = datos_topico['frecuencia'].rolling(window=7, min_periods=1).mean()
                
                # Calcular velocidad de cambio (derivada)
                datos_topico['velocidad_cambio'] = datos_topico['frecuencia'].diff()
                
                # Calcular aceleración (segunda derivada)
                datos_topico['aceleracion'] = datos_topico['velocidad_cambio'].diff()
                
                # Identificar picos y valles
                datos_topico['es_pico'] = (
                    (datos_topico['frecuencia'] > datos_topico['frecuencia'].shift(1)) &
                    (datos_topico['frecuencia'] > datos_topico['frecuencia'].shift(-1))
                )
                
                datos_topico['es_valle'] = (
                    (datos_topico['frecuencia'] < datos_topico['frecuencia'].shift(1)) &
                    (datos_topico['frecuencia'] < datos_topico['frecuencia'].shift(-1))
                )
                
                # Calcular percentiles para detección de anomalías
                q75, q25 = datos_topico['frecuencia'].quantile([0.75, 0.25])
                iqr = q75 - q25
                datos_topico['umbral_superior'] = q75 + (1.5 * iqr)
                datos_topico['umbral_inferior'] = q25 - (1.5 * iqr)
                datos_topico['es_anomalia'] = (
                    (datos_topico['frecuencia'] > datos_topico['umbral_superior']) |
                    (datos_topico['frecuencia'] < datos_topico['umbral_inferior'])
                )
                
                # Agregar métricas por hora y día de semana para este tópico
                datos_hora = tendencias_horarias[tendencias_horarias['topico'] == topico]
                if not datos_hora.empty:
                    hora_pico = datos_hora.loc[datos_hora['frecuencia_hora'].idxmax(), 'fecha_hora']
                    datos_topico['hora_pico'] = hora_pico
                
                datos_semana = tendencias_semanales[tendencias_semanales['topico'] == topico]
                if not datos_semana.empty:
                    dia_pico = datos_semana.loc[datos_semana['frecuencia_semana'].idxmax(), 'dia_semana']
                    datos_topico['dia_semana_pico'] = dia_pico
                
                # Clasificar tendencia general
                if len(datos_topico) >= 3:
                    # Regresión lineal simple para tendencia
                    x = np.arange(len(datos_topico))
                    y = datos_topico['frecuencia'].values
                    pendiente = np.polyfit(x, y, 1)[0]
                    
                    if pendiente > 0.1:
                        datos_topico['tendencia_general'] = 'creciente'
                    elif pendiente < -0.1:
                        datos_topico['tendencia_general'] = 'decreciente'
                    else:
                        datos_topico['tendencia_general'] = 'estable'
                    
                    datos_topico['pendiente'] = pendiente
                else:
                    datos_topico['tendencia_general'] = 'insuficientes_datos'
                    datos_topico['pendiente'] = 0
                
                tendencias_finales.append(datos_topico)
            
            if tendencias_finales:
                resultado = pd.concat(tendencias_finales, ignore_index=True)
                resultado['fecha_dia'] = pd.to_datetime(resultado['fecha_dia'])
                
                # Agregar análisis comparativo entre tópicos
                for idx, row in resultado.iterrows():
                    fecha_actual = row['fecha_dia']
                    topico_actual = row['topico']
                    
                    # Comparar con otros tópicos en la misma fecha
                    misma_fecha = resultado[
                        (resultado['fecha_dia'] == fecha_actual) & 
                        (resultado['topico'] != topico_actual)
                    ]
                    
                    if not misma_fecha.empty:
                        ranking = (misma_fecha['frecuencia'] < row['frecuencia']).sum() + 1
                        total_topicos = len(misma_fecha) + 1
                        resultado.loc[idx, 'ranking_diario'] = ranking
                        resultado.loc[idx, 'percentil_diario'] = (ranking / total_topicos) * 100
                    else:
                        resultado.loc[idx, 'ranking_diario'] = 1
                        resultado.loc[idx, 'percentil_diario'] = 100
                
            else:
                resultado = pd.DataFrame()
            
            # Crear también un resumen de tendencias por tópico
            if not resultado.empty:
                resumen_tendencias = {}
                for topico in resultado['topico'].unique():
                    datos_topico = resultado[resultado['topico'] == topico]
                    
                    resumen_tendencias[topico] = {
                        'frecuencia_promedio': datos_topico['frecuencia'].mean(),
                        'frecuencia_maxima': datos_topico['frecuencia'].max(),
                        'frecuencia_minima': datos_topico['frecuencia'].min(),
                        'variabilidad': datos_topico['frecuencia'].std(),
                        'dias_activos': len(datos_topico),
                        'tendencia_general': datos_topico['tendencia_general'].iloc[0] if not datos_topico.empty else 'desconocida',
                        'pendiente': datos_topico['pendiente'].iloc[0] if 'pendiente' in datos_topico.columns else 0,
                        'picos_detectados': datos_topico['es_pico'].sum(),
                        'valles_detectados': datos_topico['es_valle'].sum(),
                        'anomalias_detectadas': datos_topico['es_anomalia'].sum(),
                        'hora_pico': datos_topico['hora_pico'].iloc[0] if 'hora_pico' in datos_topico.columns and not datos_topico['hora_pico'].isna().all() else 'N/A',
                        'dia_semana_pico': datos_topico['dia_semana_pico'].iloc[0] if 'dia_semana_pico' in datos_topico.columns and not datos_topico['dia_semana_pico'].isna().all() else 'N/A'
                    }
                
                # Guardar resumen para uso posterior
                self.resumen_tendencias = resumen_tendencias
            
            self.logger.info(f"Análisis de tendencias completado: {len(resultado)} puntos de datos, {len(tendencias_finales)} tópicos analizados")
            return resultado
            
        except Exception as e:
            self.logger.error(f"Error calculando tendencias avanzadas: {e}")
            # Fallback al método simple
            return self._analizar_tendencias_simple(df)
    
    def _analizar_tendencias_simple(self, df: pd.DataFrame) -> pd.DataFrame:
        """Método simple de fallback para análisis de tendencias"""
        try:
            df['fecha_dia'] = df['fecha'].dt.date
            tendencias = df.groupby(['fecha_dia', 'topico']).size().reset_index(name='frecuencia')
            
            # Calcular media móvil básica
            tendencias_finales = []
            for topico in tendencias['topico'].unique():
                if topico == -1:
                    continue
                datos_topico = tendencias[tendencias['topico'] == topico].copy()
                datos_topico = datos_topico.sort_values('fecha_dia')
                datos_topico['media_movil_3d'] = datos_topico['frecuencia'].rolling(window=3, min_periods=1).mean()
                tendencias_finales.append(datos_topico)
            
            if tendencias_finales:
                resultado = pd.concat(tendencias_finales, ignore_index=True)
                resultado['fecha_dia'] = pd.to_datetime(resultado['fecha_dia'])
                return resultado
            else:
                return pd.DataFrame()
        except Exception as e:
            self.logger.error(f"Error en análisis simple: {e}")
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
            if 'fecha' in df.columns and not df['fecha'].isna().all():
                # Asegurar que sea datetime
                if not pd.api.types.is_datetime64_any_dtype(df['fecha']):
                    df_temp = df.copy()
                    df_temp['fecha'] = pd.to_datetime(df_temp['fecha'], errors='coerce')
                else:
                    df_temp = df
                
                if not df_temp['fecha'].isna().all():
                    fechas_unicas = df_temp['fecha'].dt.date.nunique()
                    metricas['dias_con_noticias'] = fechas_unicas
                    metricas['fecha_inicio'] = df_temp['fecha'].min().strftime('%Y-%m-%d')
                    metricas['fecha_fin'] = df_temp['fecha'].max().strftime('%Y-%m-%d')
                    
                    # Rango de fechas legible
                    metricas['rango_fechas'] = f"{metricas['fecha_inicio']} a {metricas['fecha_fin']}"
                else:
                    metricas['dias_con_noticias'] = 0
                    metricas['fecha_inicio'] = 'N/A'
                    metricas['fecha_fin'] = 'N/A'
                    metricas['rango_fechas'] = 'N/A'
            else:
                metricas['dias_con_noticias'] = 0
                metricas['fecha_inicio'] = 'N/A'
                metricas['fecha_fin'] = 'N/A'
                metricas['rango_fechas'] = 'N/A'
            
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
    def generar_analisis_avanzado(self, df: pd.DataFrame) -> dict:
        """Generar análisis avanzado con insights detallados"""
        self.logger.info("Generando análisis avanzado...")
        
        analisis = {
            'palabras_clave': {},
            'similitud_topicos': {},
            'analisis_sentimientos': {},
            'correlaciones': {},
            'insights_temporales': {},
            'deteccion_eventos': []
        }
        
        try:
            # Análisis de palabras clave por tópico
            if hasattr(self, 'modelo_lda') and self.modelo_lda:
                for topico_id in range(self.num_topics):
                    palabras = self.modelo_lda.show_topic(topico_id, 20)
                    analisis['palabras_clave'][topico_id] = [
                        {'palabra': palabra, 'peso': float(peso)} 
                        for palabra, peso in palabras
                    ]
            
            # Análisis de correlaciones entre fuentes y tópicos
            if 'source_name' in df.columns and 'topico' in df.columns:
                crosstab = pd.crosstab(df['source_name'], df['topico'])
                # Normalizar por filas para obtener probabilidades
                crosstab_norm = crosstab.div(crosstab.sum(axis=1), axis=0)
                analisis['correlaciones']['fuente_topico'] = crosstab_norm.to_dict()
            
            # Detección de eventos (picos anómalos en frecuencia)
            if 'fecha' in df.columns and 'topico' in df.columns:
                df_eventos = df.copy()
                df_eventos['fecha_dia'] = df_eventos['fecha'].dt.date
                
                eventos_por_dia = df_eventos.groupby(['fecha_dia', 'topico']).size().reset_index(name='freq')
                
                for topico in eventos_por_dia['topico'].unique():
                    if topico == -1:
                        continue
                        
                    datos_topico = eventos_por_dia[eventos_por_dia['topico'] == topico]
                    
                    if len(datos_topico) > 3:
                        q75 = datos_topico['freq'].quantile(0.75)
                        q25 = datos_topico['freq'].quantile(0.25)
                        iqr = q75 - q25
                        umbral = q75 + (1.5 * iqr)
                        
                        eventos = datos_topico[datos_topico['freq'] > umbral]
                        
                        for _, evento in eventos.iterrows():
                            # Obtener noticias representativas del evento
                            noticias_evento = df[
                                (df['fecha'].dt.date == evento['fecha_dia']) &
                                (df['topico'] == topico)
                            ]
                            
                            if not noticias_evento.empty:
                                analisis['deteccion_eventos'].append({
                                    'fecha': str(evento['fecha_dia']),
                                    'topico': topico,
                                    'frecuencia': int(evento['freq']),
                                    'umbral': float(umbral),
                                    'intensidad': float(evento['freq'] / umbral),
                                    'titulos_muestra': noticias_evento['titulo_completo'].head(3).tolist(),
                                    'fuentes_involucradas': noticias_evento['source_name'].unique().tolist()
                                })
            
            # Insights temporales
            if 'fecha' in df.columns:
                df_temporal = df.copy()
                df_temporal['hora'] = df_temporal['fecha'].dt.hour
                df_temporal['dia_semana'] = df_temporal['fecha'].dt.dayofweek
                df_temporal['mes'] = df_temporal['fecha'].dt.month
                
                # Patrones por hora
                patrones_hora = df_temporal.groupby('hora').size()
                hora_pico = patrones_hora.idxmax()
                hora_valle = patrones_hora.idxmin()
                
                # Patrones por día de semana
                patrones_semana = df_temporal.groupby('dia_semana').size()
                dias_semana = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo']
                dia_pico = dias_semana[patrones_semana.idxmax()]
                dia_valle = dias_semana[patrones_semana.idxmin()]
                
                analisis['insights_temporales'] = {
                    'hora_pico_global': int(hora_pico),
                    'hora_valle_global': int(hora_valle),
                    'dia_pico_global': dia_pico,
                    'dia_valle_global': dia_valle,
                    'distribucion_horaria': patrones_hora.to_dict(),
                    'distribucion_semanal': dict(zip(dias_semana, [patrones_semana.get(i, 0) for i in range(7)]))
                }
            
            self.logger.info("Análisis avanzado completado")
            return analisis
            
        except Exception as e:
            self.logger.error(f"Error en análisis avanzado: {e}")
            return analisis
    
    def generar_reporte_insights(self, df: pd.DataFrame, analisis_avanzado: dict) -> str:
        """Generar reporte textual con insights principales"""
        insights = []
        
        try:
            # Insights básicos
            total_noticias = len(df)
            fuentes_unicas = df['source_name'].nunique() if 'source_name' in df.columns else 0
            
            insights.append("📊 ANÁLISIS GENERAL:")
            insights.append(f"• Se procesaron {total_noticias:,} noticias de {fuentes_unicas} fuentes diferentes")
            
            # Insights de tópicos
            if 'topico' in df.columns:
                topicos_validos = df[df['topico'] != -1]['topico'].nunique()
                topico_principal = df[df['topico'] != -1]['topico'].mode().iloc[0] if not df[df['topico'] != -1].empty else None
                
                insights.append(f"• Se identificaron {topicos_validos} tópicos principales")
                if topico_principal is not None:
                    noticias_principal = len(df[df['topico'] == topico_principal])
                    porcentaje = (noticias_principal / total_noticias) * 100
                    insights.append(f"• El tópico {topico_principal} es dominante con {noticias_principal} noticias ({porcentaje:.1f}%)")
            
            # Insights temporales
            if 'insights_temporales' in analisis_avanzado and analisis_avanzado['insights_temporales']:
                temp_insights = analisis_avanzado['insights_temporales']
                insights.append("\n⏰ PATRONES TEMPORALES:")
                insights.append(f"• Hora de mayor actividad: {temp_insights.get('hora_pico_global', 'N/A')}:00")
                insights.append(f"• Día de mayor actividad: {temp_insights.get('dia_pico_global', 'N/A')}")
            
            # Insights de eventos
            if 'deteccion_eventos' in analisis_avanzado and analisis_avanzado['deteccion_eventos']:
                eventos = analisis_avanzado['deteccion_eventos']
                insights.append("\n🔥 EVENTOS DETECTADOS:")
                insights.append(f"• Se detectaron {len(eventos)} eventos/picos anómalos de actividad")
                
                # Mostrar el evento más intenso
                evento_principal = max(eventos, key=lambda x: x['intensidad'])
                insights.append(f"• Evento más intenso: {evento_principal['fecha']} (Tópico {evento_principal['topico']}, {evento_principal['frecuencia']} noticias)")
            
            # Insights de fuentes
            if 'source_name' in df.columns:
                fuente_principal = df['source_name'].value_counts().index[0]
                noticias_fuente = df['source_name'].value_counts().iloc[0]
                porcentaje_fuente = (noticias_fuente / total_noticias) * 100
                
                insights.append("\n📰 FUENTES:")
                insights.append(f"• Fuente más activa: {fuente_principal} ({noticias_fuente} noticias, {porcentaje_fuente:.1f}%)")
            
            # Insights de calidad
            if 'texto_limpio' in df.columns:
                longitud_promedio = df['texto_limpio'].str.len().mean()
                insights.append("\n📝 CALIDAD DE CONTENIDO:")
                insights.append(f"• Longitud promedio de texto procesado: {longitud_promedio:.0f} caracteres")
            
            return "\n".join(insights)
            
        except Exception as e:
            self.logger.error(f"Error generando reporte de insights: {e}")
            return "Error generando insights automáticos"

    # ... (mantener el resto de métodos sin emojis en los logs)

def procesar_csv_completo(csv_path: str, num_topics: int = 6):
    """Función principal para procesar el CSV completo"""
    import sys
    import os
    # Agregar el directorio actual al path si no está
    current_dir = os.path.dirname(__file__)
    if current_dir not in sys.path:
        sys.path.append(current_dir)
    
    from utils import setup_logging
    logger = setup_logging()
    
    try:
        analizador = AnalizadorNoticias(num_topics=num_topics)
        
        # Ejecutar pipeline completo
        df = analizador.cargar_datos(csv_path)
        df_procesado = analizador.preparar_datos(df)
        df_con_topicos = analizador.entrenar_modelo_topicos(df_procesado)
        tendencias = analizador.analizar_tendencias_temporales(df_con_topicos)
        metricas = analizador.generar_metricas(df_con_topicos)
        analisis_avanzado = analizador.generar_analisis_avanzado(df_con_topicos)
        reporte_insights = analizador.generar_reporte_insights(df_con_topicos, analisis_avanzado)
        
        logger.info("Procesamiento completado exitosamente!")
        
        return {
            'datos': df_con_topicos,
            'tendencias': tendencias,
            'metricas': metricas,
            'analizador': analizador,
            'analisis_avanzado': analisis_avanzado,
            'reporte_insights': reporte_insights
        }
        
    except Exception as e:
        logger.error(f"Error en el procesamiento: {e}")
        raise