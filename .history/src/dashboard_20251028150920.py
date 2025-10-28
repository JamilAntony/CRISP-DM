# src/dashboard.py
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import sys
import os

# Agregar el directorio src al path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.processor import procesar_csv_completo
from src.utils import setup_logging

# Configurar logging
logger = setup_logging()

def configurar_pagina():
    """Configurar la página de Streamlit"""
    st.set_page_config(
        page_title="Analizador de Noticias CRISP-DM",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # CSS personalizado
    st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem;
    }
    </style>
    """, unsafe_allow_html=True)

def mostrar_sidebar():
    """Mostrar barra lateral con configuración"""
    with st.sidebar:
        st.image("https://via.placeholder.com/150x50/1f77b4/ffffff?text=NEWS+AI", use_container_width=True)
        
        st.header("⚙️ Configuración del Análisis")
        
        num_topics = st.slider(
            "Número de tópicos a identificar",
            min_value=3,
            max_value=10,
            value=6,
            help="Cantidad de temas diferentes que el modelo intentará identificar"
        )
        
        st.markdown("---")
        st.subheader("📁 Cargar Datos")
        
        uploaded_file = st.file_uploader(
            "Sube tu archivo CSV",
            type=['csv'],
            help="El CSV debe contener las columnas requeridas"
        )
        
        st.markdown("---")
        st.subheader("ℹ️ Información")
        st.info(
            "Este sistema sigue la metodología CRISP-DM para el análisis "
            "de tendencias en noticias mediante técnicas de NLP y ML."
        )
        
        return uploaded_file, num_topics

def mostrar_metricas_principales(metricas):
    """Mostrar tarjetas con métricas principales"""
    st.subheader("📈 Métricas Principales")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Noticias",
            metricas['total_noticias'],
            help="Número total de noticias procesadas"
        )
    
    with col2:
        st.metric(
            "Fuentes Únicas",
            metricas['fuentes_unicas'],
            help="Cantidad de diferentes fuentes de noticias"
        )
    
    with col3:
        topicos_identificados = metricas.get('topicos_identificados', 'N/A')
        st.metric(
            "Tópicos Identificados",
            topicos_identificados,
            help="Número de temas diferentes identificados"
        )
    
    with col4:
        st.metric(
            "Días Analizados",
            metricas['dias_con_noticias'],
            help="Rango temporal del análisis"
        )

def mostrar_tendencias(tendencias, analizador=None):
    """Mostrar gráficos avanzados de tendencias temporales"""
    if len(tendencias) == 0:
        st.warning("No hay suficientes datos para mostrar tendencias temporales")
        return
    
    st.subheader("📈 Análisis de Tendencias Temporales")
    
    # Gráfico principal de tendencias
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Selector de tipo de visualización
        tipo_viz = st.selectbox(
            "Tipo de visualización:",
            ["Media Móvil 3 días", "Frecuencia Diaria", "Media Móvil 7 días", "Velocidad de Cambio"],
            key="tipo_tendencia"
        )
        
        # Mapear selección a columna
        columna_map = {
            "Media Móvil 3 días": "media_movil_3d",
            "Frecuencia Diaria": "frecuencia", 
            "Media Móvil 7 días": "media_movil_7d",
            "Velocidad de Cambio": "velocidad_cambio"
        }
        
        columna_y = columna_map.get(tipo_viz, "frecuencia")
        
        # Verificar si la columna existe
        if columna_y not in tendencias.columns:
            columna_y = "frecuencia"  # Fallback
        
        # Crear nombres descriptivos para los tópicos en el gráfico
        if analizador and hasattr(analizador, 'get_nombre_topico'):
            tendencias['topico_nombre'] = tendencias['topico'].apply(
                lambda x: f"Tópico {x} - {analizador.get_nombre_topico(x)}" if x != -1 else "Sin clasificar"
            )
            color_col = 'topico_nombre'
        else:
            tendencias['topico_nombre'] = tendencias['topico'].apply(
                lambda x: f"Tópico {x}" if x != -1 else "Sin clasificar"
            )
            color_col = 'topico_nombre'
        
        fig_tendencias = px.line(
            tendencias,
            x='fecha_dia',
            y=columna_y,
            color=color_col,
            title=f'Evolución de Tópicos - {tipo_viz}',
            labels={
                columna_y: tipo_viz,
                'fecha_dia': 'Fecha',
                color_col: 'Tópico'
            },
            markers=True
        )
        
        # Marcar anomalías si existen
        if 'es_anomalia' in tendencias.columns:
            anomalias = tendencias[tendencias['es_anomalia'] == True]
            if not anomalias.empty:
                fig_tendencias.add_scatter(
                    x=anomalias['fecha_dia'],
                    y=anomalias[columna_y],
                    mode='markers',
                    marker=dict(size=12, color='red', symbol='x'),
                    name='Anomalías',
                    showlegend=True
                )
        
        # Marcar picos si existen
        if 'es_pico' in tendencias.columns:
            picos = tendencias[tendencias['es_pico'] == True]
            if not picos.empty:
                fig_tendencias.add_scatter(
                    x=picos['fecha_dia'],
                    y=picos[columna_y],
                    mode='markers',
                    marker=dict(size=10, color='gold', symbol='triangle-up'),
                    name='Picos',
                    showlegend=True
                )
        
        fig_tendencias.update_layout(
            height=500,
            showlegend=True,
            xaxis_title="Fecha",
            yaxis_title=tipo_viz,
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_tendencias, use_container_width=True)
    
    with col2:
        st.write("**Métricas de Tendencias:**")
        
        # Mostrar resumen de tendencias si está disponible
        if hasattr(analizador, 'resumen_tendencias'):
            topico_select = st.selectbox(
                "Tópico:",
                list(analizador.resumen_tendencias.keys()),
                key="topico_metricas"
            )
            
            if topico_select in analizador.resumen_tendencias:
                resumen = analizador.resumen_tendencias[topico_select]
                
                st.metric("Frecuencia Promedio", f"{resumen['frecuencia_promedio']:.1f}")
                st.metric("Frecuencia Máxima", resumen['frecuencia_maxima'])
                st.metric("Tendencia General", resumen['tendencia_general'].title())
                
                if resumen['picos_detectados'] > 0:
                    st.metric("Picos Detectados", resumen['picos_detectados'])
                
                if resumen['anomalias_detectadas'] > 0:
                    st.metric("Anomalías", resumen['anomalias_detectadas'])
                
                if resumen['hora_pico'] != 'N/A':
                    st.write(f"**Hora Pico:** {resumen['hora_pico']}:00")
                
                if resumen['dia_semana_pico'] != 'N/A':
                    st.write(f"**Día Pico:** {resumen['dia_semana_pico']}")
    
    # Gráficos adicionales en una segunda fila
    if len(tendencias) > 1:
        st.subheader("📊 Análisis Comparativo")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Heatmap de actividad por tópico y día
            if 'topico' in tendencias.columns and 'fecha_dia' in tendencias.columns:
                pivot_data = tendencias.pivot_table(
                    values='frecuencia',
                    index='topico',
                    columns='fecha_dia',
                    aggfunc='sum',
                    fill_value=0
                )
                
                if not pivot_data.empty and pivot_data.shape[1] > 1:
                    fig_heatmap = px.imshow(
                        pivot_data.values,
                        x=[d.strftime('%Y-%m-%d') for d in pivot_data.columns],
                        y=[f"Tópico {t}" for t in pivot_data.index],
                        title="Mapa de Calor: Actividad por Tópico y Día",
                        color_continuous_scale="viridis",
                        aspect="auto"
                    )
                    fig_heatmap.update_layout(height=400)
                    st.plotly_chart(fig_heatmap, use_container_width=True)
        
        with col2:
            # Distribución de frecuencias por tópico
            if 'frecuencia' in tendencias.columns:
                fig_box = px.box(
                    tendencias,
                    x='topico',
                    y='frecuencia',
                    title="Distribución de Frecuencias por Tópico",
                    labels={'topico': 'Tópico', 'frecuencia': 'Frecuencia Diaria'}
                )
                fig_box.update_layout(height=400)
                st.plotly_chart(fig_box, use_container_width=True)
    
    # Tabla resumen de tendencias
    if hasattr(analizador, 'resumen_tendencias') and analizador.resumen_tendencias:
        st.subheader("📋 Resumen de Tendencias por Tópico")
        
        resumen_df = pd.DataFrame(analizador.resumen_tendencias).T
        resumen_df = resumen_df.round(2)
        
        # Formatear columnas para mejor visualización
        columnas_mostrar = [
            'frecuencia_promedio', 'frecuencia_maxima', 'tendencia_general',
            'variabilidad', 'picos_detectados', 'anomalias_detectadas'
        ]
        
        resumen_display = resumen_df[
            [col for col in columnas_mostrar if col in resumen_df.columns]
        ]
        
        st.dataframe(resumen_display, use_container_width=True)

def mostrar_distribucion(datos, metricas):
    """Mostrar gráficos de distribución"""
    st.subheader("📊 Distribución del Contenido")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Distribución por fuente (top 8)
        if 'noticias_por_fuente' in metricas:
            fuentes_df = pd.DataFrame([
                {'fuente': k, 'cantidad': v} 
                for k, v in list(metricas['noticias_por_fuente'].items())[:8]
            ])
            
            fig_fuentes = px.pie(
                fuentes_df,
                values='cantidad',
                names='fuente',
                title='Distribución por Fuente (Top 8)',
                hole=0.4
            )
            st.plotly_chart(fig_fuentes, use_container_width=True)
    
    with col2:
        # Distribución por tópico
        if 'topico' in datos.columns:
            topicos_df = datos[datos['topico'] != -1]['topico'].value_counts().reset_index()
            topicos_df.columns = ['topico', 'cantidad']
            
            # Agregar nombres descriptivos si están disponibles
            if 'nombre_topico' in datos.columns:
                nombres_map = datos[['topico', 'nombre_topico']].drop_duplicates().set_index('topico')['nombre_topico'].to_dict()
                topicos_df['topico_nombre'] = topicos_df['topico'].map(nombres_map)
                topicos_df['topico_display'] = topicos_df['topico_nombre'].fillna('Tópico ' + topicos_df['topico'].astype(str))
            else:
                topicos_df['topico_display'] = 'Tópico ' + topicos_df['topico'].astype(str)
            
            fig_topicos = px.bar(
                topicos_df,
                x='topico_display',
                y='cantidad',
                title='Distribución de Noticias por Tópico',
                color='cantidad',
                color_continuous_scale='viridis'
            )
            fig_topicos.update_xaxes(title="Tópico")
            fig_topicos.update_yaxes(title="Número de Noticias")
            st.plotly_chart(fig_topicos, use_container_width=True)

def mostrar_analisis_avanzado(analisis_avanzado, reporte_insights):
    """Mostrar análisis avanzado con insights automáticos"""
    st.subheader("🧠 Análisis Avanzado e Insights")
    
    # Mostrar reporte de insights
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📋 Reporte Automático de Insights")
        st.text_area(
            "Insights principales detectados:",
            value=reporte_insights,
            height=300,
            help="Análisis automático de patrones y tendencias"
        )
    
    with col2:
        st.subheader("🔍 Exploración Interactiva")
        
        # Selector de tipo de análisis
        tipo_analisis = st.selectbox(
            "Explorar:",
            ["Palabras Clave", "Eventos Detectados", "Patrones Temporales", "Correlaciones"],
            key="tipo_analisis"
        )
        
        if tipo_analisis == "Palabras Clave" and 'palabras_clave' in analisis_avanzado:
            topico_sel = st.selectbox(
                "Tópico:",
                list(analisis_avanzado['palabras_clave'].keys()),
                key="topico_palabras"
            )
            
            if topico_sel in analisis_avanzado['palabras_clave']:
                palabras = analisis_avanzado['palabras_clave'][topico_sel]
                for palabra_info in palabras[:10]:
                    st.write(f"• {palabra_info['palabra']}: {palabra_info['peso']:.3f}")
        
        elif tipo_analisis == "Eventos Detectados" and analisis_avanzado['deteccion_eventos']:
            st.write(f"**{len(analisis_avanzado['deteccion_eventos'])} eventos detectados**")
            
            for i, evento in enumerate(analisis_avanzado['deteccion_eventos'][:5]):
                with st.expander(f"Evento {i+1}: {evento['fecha']}"):
                    st.write(f"**Tópico:** {evento['topico']}")
                    st.write(f"**Frecuencia:** {evento['frecuencia']} noticias")
                    st.write(f"**Intensidad:** {evento['intensidad']:.1f}x")
                    st.write(f"**Fuentes:** {', '.join(evento['fuentes_involucradas'][:3])}")
    
    # Gráficos de análisis avanzado
    if 'insights_temporales' in analisis_avanzado:
        st.subheader("⏰ Análisis de Patrones Temporales")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Gráfico de distribución horaria
            dist_horaria = analisis_avanzado['insights_temporales']['distribucion_horaria']
            
            if dist_horaria:
                horas_df = pd.DataFrame([
                    {'hora': hora, 'frecuencia': freq}
                    for hora, freq in dist_horaria.items()
                ])
                
                fig_horas = px.bar(
                    horas_df,
                    x='hora',
                    y='frecuencia',
                    title='Distribución de Noticias por Hora del Día',
                    labels={'hora': 'Hora', 'frecuencia': 'Número de Noticias'}
                )
                
                # Marcar hora pico
                hora_pico = analisis_avanzado['insights_temporales']['hora_pico_global']
                fig_horas.add_vline(
                    x=hora_pico, 
                    line_dash="dash", 
                    line_color="red",
                    annotation_text=f"Pico: {hora_pico}:00"
                )
                
                st.plotly_chart(fig_horas, use_container_width=True)
        
        with col2:
            # Gráfico de distribución semanal
            dist_semanal = analisis_avanzado['insights_temporales']['distribucion_semanal']
            
            if dist_semanal:
                dias_df = pd.DataFrame([
                    {'dia': dia, 'frecuencia': freq}
                    for dia, freq in dist_semanal.items()
                ])
                
                fig_dias = px.bar(
                    dias_df,
                    x='dia',
                    y='frecuencia',
                    title='Distribución de Noticias por Día de la Semana',
                    labels={'dia': 'Día', 'frecuencia': 'Número de Noticias'}
                )
                
                # Marcar día pico
                dia_pico = analisis_avanzado['insights_temporales']['dia_pico_global']
                fig_dias.update_xaxes(categoryorder='array', categoryarray=[
                    'Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'
                ])
                
                st.plotly_chart(fig_dias, use_container_width=True)
    
    # Mostrar eventos en timeline si hay datos
    if analisis_avanzado['deteccion_eventos']:
        st.subheader("🔥 Timeline de Eventos Detectados")
        
        eventos_df = pd.DataFrame(analisis_avanzado['deteccion_eventos'])
        eventos_df['fecha'] = pd.to_datetime(eventos_df['fecha'])
        
        fig_timeline = px.scatter(
            eventos_df,
            x='fecha',
            y='topico',
            size='intensidad',
            color='frecuencia',
            title='Timeline de Eventos Anómalos por Tópico',
            labels={
                'fecha': 'Fecha',
                'topico': 'Tópico',
                'intensidad': 'Intensidad del Evento',
                'frecuencia': 'Frecuencia'
            },
            hover_data=['frecuencia', 'intensidad']
        )
        
        fig_timeline.update_layout(height=400)
        st.plotly_chart(fig_timeline, use_container_width=True)
        
        # Tabla detallada de eventos
        with st.expander("Ver detalles de todos los eventos"):
            eventos_display = eventos_df[[
                'fecha', 'topico', 'frecuencia', 'intensidad'
            ]].round(2)
            st.dataframe(eventos_display, use_container_width=True)

def mostrar_analisis_detallado(datos, analisis_avanzado=None):
    """Mostrar análisis detallado por tópico con información avanzada"""
    st.subheader("🔍 Análisis Detallado por Tópico")
    
    if 'topico' not in datos.columns:
        st.warning("No se pudieron identificar tópicos en los datos")
        return
    
    topicos_validos = [t for t in datos['topico'].unique() if t != -1]
    
    if not topicos_validos:
        st.warning("No hay tópicos válidos para mostrar")
        return
    
    # Crear mapeo de tópicos a nombres si está disponible
    topicos_display = {}
    if 'nombre_topico' in datos.columns:
        nombres_map = datos[datos['topico'].isin(topicos_validos)][['topico', 'nombre_topico']].drop_duplicates()
        for _, row in nombres_map.iterrows():
            topicos_display[row['topico']] = f"Tópico {row['topico']} - {row['nombre_topico']}"
    else:
        topicos_display = {t: f"Tópico {t}" for t in topicos_validos}
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        # Crear lista de opciones para el selectbox
        opciones_topicos = [topicos_display[t] for t in sorted(topicos_validos)]
        opcion_seleccionada = st.selectbox(
            "Selecciona un tópico:",
            opciones_topicos,
            key="topico_selector"
        )
        
        # Obtener el ID del tópico seleccionado
        topico_seleccionado = None
        for tid, nombre in topicos_display.items():
            if nombre == opcion_seleccionada:
                topico_seleccionado = tid
                break
        
        # Estadísticas del tópico seleccionado
        datos_topico = datos[datos['topico'] == topico_seleccionado]
        st.metric("Noticias en este tópico", len(datos_topico))
        if 'confianza_topico' in datos_topico.columns:
            st.metric("Confianza promedio", f"{datos_topico['confianza_topico'].mean():.2%}")
        
        # Mostrar palabras clave si están disponibles
        if analisis_avanzado and 'palabras_clave' in analisis_avanzado:
            if topico_seleccionado in analisis_avanzado['palabras_clave']:
                st.subheader("🏷️ Palabras Clave")
                palabras = analisis_avanzado['palabras_clave'][topico_seleccionado][:8]
                for palabra_info in palabras:
                    st.write(f"• {palabra_info['palabra']}")

    with col2:
        if topico_seleccionado is not None:
            # Obtener el nombre descriptivo del tópico
            nombre_topico = f"Tópico {topico_seleccionado}"
            if 'nombre_topico' in datos.columns:
                nombres_unicos = datos[datos['topico'] == topico_seleccionado]['nombre_topico'].unique()
                if len(nombres_unicos) > 0:
                    nombre_topico = nombres_unicos[0]
            
            # Mostrar noticias del tópico seleccionado
            st.write(f"**Noticias de {nombre_topico}:**")
            
            # Gráfico de evolución temporal del tópico
            datos_temporales = datos_topico.copy()
            if 'fecha' in datos_temporales.columns:
                datos_temporales['fecha_dia'] = datos_temporales['fecha'].dt.date
                evolucion = datos_temporales.groupby('fecha_dia').size().reset_index(name='frecuencia')
                evolucion['fecha_dia'] = pd.to_datetime(evolucion['fecha_dia'])
                
                if len(evolucion) > 1:
                    fig_evolucion = px.line(
                        evolucion,
                        x='fecha_dia',
                        y='frecuencia',
                        title=f'Evolución Temporal de {nombre_topico}',
                        markers=True
                    )
                    fig_evolucion.update_layout(height=300)
                    st.plotly_chart(fig_evolucion, use_container_width=True)
        
        # Tabla de noticias
        columnas_mostrar = ['titulo_completo', 'source_name', 'fecha']
        if 'confianza_topico' in datos.columns:
            columnas_mostrar.append('confianza_topico')
        
        datos_mostrar = datos_topico[columnas_mostrar].head(10)
        
        for idx, row in datos_mostrar.iterrows():
            with st.expander(f"📰 {row['titulo_completo'][:80]}..."):
                st.write(f"**Fuente:** {row['source_name']}")
                st.write(f"**Fecha:** {row['fecha'].strftime('%Y-%m-%d %H:%M')}")
                if 'confianza_topico' in row:
                    st.write(f"**Confianza:** {row['confianza_topico']:.2%}")
                if 'abstract' in datos_topico.columns:
                    abstract = datos_topico.loc[idx, 'abstract']
                    if pd.notna(abstract):
                        st.write(f"**Resumen:** {abstract[:200]}...")

def mostrar_datos_tabla(datos):
    """Mostrar tabla de datos procesados"""
    st.subheader("📋 Datos Procesados")
    
    columnas_mostrar = ['titulo_completo', 'source_name', 'fecha', 'topico']
    if 'nombre_topico' in datos.columns:
        columnas_mostrar.append('nombre_topico')
    if 'confianza_topico' in datos.columns:
        columnas_mostrar.append('confianza_topico')
    if 'category_name' in datos.columns:
        columnas_mostrar.append('category_name')
    
    # Preparar datos para mostrar
    datos_mostrar = datos[columnas_mostrar].head(100).copy()
    
    # Renombrar columnas para mejor presentación
    nombres_columnas = {
        'titulo_completo': 'Título',
        'source_name': 'Fuente',
        'fecha': 'Fecha',
        'topico': 'ID Tópico',
        'nombre_topico': 'Tópico',
        'confianza_topico': 'Confianza',
        'category_name': 'Categoría'
    }
    
    datos_mostrar = datos_mostrar.rename(columns=nombres_columnas)
    
    st.dataframe(
        datos_mostrar,
        use_container_width=True,
        height=400
    )
    
    # Botón de descarga
    csv_descarga = datos.to_csv(index=False)
    st.download_button(
        label="📥 Descargar datos procesados (CSV)",
        data=csv_descarga,
        file_name="noticias_procesadas.csv",
        mime="text/csv",
        help="Descargar todos los datos procesados con tópicos asignados"
    )

def mostrar_resumen_ejecutivo(metricas):
    """Mostrar resumen ejecutivo"""
    st.subheader("📋 Resumen Ejecutivo")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Métricas Clave:**")
        st.json({
            k: v for k, v in metricas.items() 
            if k not in ['noticias_por_fuente', 'distribucion_topicos']
        })
    
    with col2:
        st.write("**Top Fuentes:**")
        if 'noticias_por_fuente' in metricas:
            for fuente, cantidad in list(metricas['noticias_por_fuente'].items())[:5]:
                st.write(f"• {fuente}: {cantidad} noticias")

def main():
    """Función principal de la aplicación"""
    configurar_pagina()
    
    # Header principal
    st.markdown('<h1 class="main-header">📊 Analizador de Tendencias de Noticias</h1>', unsafe_allow_html=True)
    st.markdown("**Metodología CRISP-DM aplicada a análisis de noticias mediante NLP y Machine Learning**")
    
    # Sidebar - CORRECCIÓN: Esta línea debe llamar a mostrar_sidebar()
    uploaded_file, num_topics = mostrar_sidebar()
    
    if uploaded_file is not None:
        try:
            with st.spinner('🔍 Procesando noticias... Esto puede tomar unos minutos dependiendo del tamaño del dataset'):
                # Procesar el archivo
                resultado = procesar_csv_completo(uploaded_file, num_topics)
                datos = resultado['datos']
                tendencias = resultado['tendencias']
                metricas = resultado['metricas']
                analizador = resultado['analizador']
                analisis_avanzado = resultado.get('analisis_avanzado', {})
                reporte_insights = resultado.get('reporte_insights', "No disponible")
            
            # Mostrar resultados en pestañas
            tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
                "📊 Dashboard", 
                "📈 Tendencias", 
                "🧠 Análisis Avanzado",
                "🔍 Análisis Detallado", 
                "📋 Datos", 
                "📄 Resumen"
            ])
            
            with tab1:
                mostrar_metricas_principales(metricas)
                mostrar_distribucion(datos, metricas)
            
            with tab2:
                mostrar_tendencias(tendencias, analizador)
            
            with tab3:
                mostrar_analisis_avanzado(analisis_avanzado, reporte_insights)
            
            with tab4:
                mostrar_analisis_detallado(datos, analisis_avanzado)
            
            with tab5:
                mostrar_datos_tabla(datos)
            
            with tab6:
                mostrar_resumen_ejecutivo(metricas)
                
        except Exception as e:
            st.error(f"❌ Error al procesar el archivo: {str(e)}")
            st.info("💡 Asegúrate de que el CSV tenga las columnas requeridas y el formato correcto")
            
    else:
        # Pantalla de bienvenida
        st.info("👆 Por favor, sube un archivo CSV para comenzar el análisis")
        
        with st.expander("📋 Columnas esperadas en el CSV"):
            st.write("""
            **Columnas mínimas requeridas:**
            - `article_id`: Identificador único
            - `article_title`: Título original
            - `article_published_at`: Fecha de publicación
            - `source_name`: Nombre de la fuente
            - `snapshot_title`: Título del snapshot
            - `snapshot_abstract`: Resumen/abstract
            
            **Columnas opcionales (recomendadas):**
            - `category_name`: Categoría de la noticia
            - `article_tags`: Etiquetas
            - `snapshot_authors`: Autores
            - `snapshot_published_at`: Fecha del snapshot
            """)
        
        with st.expander("🎯 Objetivos del Análisis CRISP-DM"):
            st.write("""
            1. **Comprensión del Negocio**: Identificar tendencias y temas relevantes
            2. **Comprensión de Datos**: Analizar estructura y calidad de los datos
            3. **Preparación de Datos**: Limpieza y transformación de texto
            4. **Modelado**: Identificación de tópicos con LDA
            5. **Evaluación**: Métricas de calidad y relevancia
            6. **Despliegue**: Dashboard interactivo para insights
            """)

if __name__ == "__main__":
    main()