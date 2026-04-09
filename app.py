import streamlit as st
import pandas as pd
import plotly.express as px
import os

# Configuración inicial de la página
st.set_page_config(page_title="Ploufy", layout="wide", page_icon="🎵")

# Opcional: Inyección de CSS para refinar el estilo (botones Spotify, bordes, headers)
st.markdown("""
<style>
    /* Estilizar botones como el verde de Spotify */
    .stButton>button {
        background-color: #1DB954;
        color: white;
        border-radius: 50px;
        border: none;
        padding: 10px 24px;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #1ed760;
        color: white;
    }
    /* Encabezados verdes o blancos vibrantes */
    h1, h2, h3 {
        color: #1DB954 !important;
        font-weight: 800;
    }
</style>
""", unsafe_allow_html=True)

# --- FUNCIONES DE CARGA Y PROCESAMIENTO ---
@st.cache_data
def load_data():
    file_path = "dataset.csv"
    if os.path.exists(file_path):
        df = pd.read_csv(file_path)
    else:
        st.error(f"No se encontró el archivo {file_path}. Asegúrate de tener el dataset de Huggingface en la carpeta raíz.")
        return pd.DataFrame()
    
    # Limpieza básica
    if 'track_id' in df.columns:
        df = df.drop_duplicates(subset=['track_id'])
    if 'track_name' in df.columns and 'artists' in df.columns:
        df = df.dropna(subset=['track_name', 'artists'])
        
    return df

# --- UI PRINCIPAL ---
st.title("🎵 Ploufy - Dashboard Analítico")
st.markdown("""
Esta aplicación aborda el **ciclo de vida del dato**: permite su obtención (carga de dataset local proporcionado), filtrado y procesamiento, y finalmente su análisis y visualización para la toma de decisiones empresariales en la industria musical.
""")

df = load_data()

if df.empty:
    st.stop()

# Vistazo rápido a los datos originales y descarga
with st.expander("Ver Muestra y Descargar Datos Crudos (Procesamiento)"):
    st.dataframe(df.head(100))
    
    # Función para descargar el dataset
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Descargar Dataset Original",
        data=csv,
        file_name='dataset_ploufy.csv',
        mime='text/csv',
    )

st.markdown("---")

# ----------------------------------------
# KPI 1: Canciones Más Populares (Top Hits)
# ----------------------------------------
st.header("KPI 1: Tracks Más Populares (Best Sellers) 👑")
st.write("**Justificación:** Muestra las canciones con mayor popularidad global. Para un catálogo o disquera, indica exactamente qué tracks deben ser promocionados (p. ej. incluirlos en las playlists Top 50), equivalentes a los 'best sellers' en un ecommerce.")

col1, col2 = st.columns([1, 2])
with col1:
    top_n = st.slider("Mostrar Top:", min_value=5, max_value=30, value=10, key='kpi1')
    cols = ['track_name', 'artists', 'popularity']
    if 'track_genre' in df.columns: cols.append('track_genre')
    top_tracks = df.nlargest(top_n, 'popularity')[cols]
    st.dataframe(top_tracks, hide_index=True)

with col2:
    # Gráfico adaptado a tema oscuro con toques verdes
    fig1 = px.bar(top_tracks, x='popularity', y='track_name', orientation='h', 
                  text='popularity',
                  title=f"Top {top_n} Canciones por Popularidad",
                  template='plotly_dark')
    fig1.update_traces(marker_color='#1DB954') # Verde Spotify
    fig1.update_layout(yaxis={'categoryorder':'total ascending'}, plot_bgcolor='#121212', paper_bgcolor='#121212')
    st.plotly_chart(fig1, use_container_width=True)

st.markdown("---")

# ----------------------------------------
# KPI 2: Popularidad Promedio por Género Literario/Musical
# ----------------------------------------
st.header("KPI 2: Impacto por Género Musical 🎸")
st.write("**Justificación:** Agrupar y promediar la popularidad por género permite a las plataformas conocer hacia dónde se dirigen las tendencias de consumo masivo, ayudando a decidir qué géneros recibirán un mayor presupuesto de marketing.")

col3, col4 = st.columns([1, 2])

if 'track_genre' in df.columns:
    genre_stats = df.groupby('track_genre')['popularity'].mean().reset_index().round(2)
    genre_stats = genre_stats.nlargest(15, 'popularity')
    with col3:
        st.dataframe(genre_stats, hide_index=True)
    with col4:
        fig2 = px.bar(genre_stats, x='track_genre', y='popularity',
                      title="Popularidad Media (Top 15 Géneros)",
                      template='plotly_dark')
        # Secuencia divergente verde-negro
        fig2.update_traces(marker_color='#1ed760')
        fig2.update_layout(xaxis_tickangle=-45, plot_bgcolor='#121212', paper_bgcolor='#121212')
        st.plotly_chart(fig2, use_container_width=True)
else:
    st.info("El dataset no contiene el campo 'track_genre'.")

st.markdown("---")

# ----------------------------------------
# KPI 3: Proporción de Contenido Explícito
# ----------------------------------------
st.header("KPI 3: Perfil del Contenido (Segmentación de Edades) 🔞")
st.write("**Justificación:** Indispensable para plataformas de recomendación y anunciantes. Mucho catálogo altamente explícito ahuyentaría a las marcas familiares o infantiles, lo que obliga a equilibrar la adquisición de licencias.")

col5, col6 = st.columns([1, 2])

if 'explicit' in df.columns:
    explicit_counts = df['explicit'].value_counts().reset_index()
    explicit_counts.columns = ['Es Explícito', 'Total de Canciones']
    explicit_counts['Es Explícito'] = explicit_counts['Es Explícito'].map({True: 'Explícito', False: 'Apto Todo Público'})
    
    with col5:
        st.dataframe(explicit_counts, hide_index=True)
    with col6:
        fig3 = px.pie(explicit_counts, values='Total de Canciones', names='Es Explícito',
                      title="Distribución de Contenido Apto vs Explícito",
                      color='Es Explícito', 
                      color_discrete_map={'Explícito': '#b3b3b3', 'Apto Todo Público': '#1DB954'},
                      hole=0.4, template='plotly_dark')
        fig3.update_layout(plot_bgcolor='#121212', paper_bgcolor='#121212')
        st.plotly_chart(fig3, use_container_width=True)
else:
    st.info("El dataset no cuenta con el campo 'explicit'.")

st.markdown("---")

# ----------------------------------------
# KPI 4: Rentabilidad de Artistas (Top Colaboradores)
# ----------------------------------------
st.header("KPI 4: Artistas Más Destacados del Catálogo 🎤")
st.write("**Justificación:** Analizar cuántas canciones tiene un artista vs su nivel de popularidad media ayuda a predecir qué artistas retienen más usuarios diarios, convirtiéndolos en los objetivos principales para colaboraciones a largo plazo (best artists).")

col7, col8 = st.columns([1, 2])

artist_stats = df.groupby('artists').agg(
    total_canciones=('track_name', 'count'),
    popularidad_media=('popularity', 'mean')
).reset_index().round(2)

# Solo considerar artistas con varias canciones (evita picos estadísticos engañosos)
min_songs = 5
artist_stats = artist_stats[artist_stats['total_canciones'] >= min_songs]

if not artist_stats.empty:
    top_artists = artist_stats.nlargest(10, 'popularidad_media')
    with col7:
        st.dataframe(top_artists, hide_index=True)
    with col8:
        fig4 = px.scatter(top_artists, x='total_canciones', y='popularidad_media',
                          size='popularidad_media', color='artists', hover_name='artists',
                          title="Artistas Top: Catálogo Voluminoso y Rentable",
                          labels={'total_canciones': 'Canciones', 'popularidad_media': 'Pop. Media'},
                          size_max=30, template='plotly_dark')
        # Forzar un tono verde uniforme
        fig4.update_traces(marker=dict(color='#1DB954', line=dict(width=1, color='DarkSlateGrey')))
        fig4.update_layout(showlegend=False, plot_bgcolor='#121212', paper_bgcolor='#121212')
        st.plotly_chart(fig4, use_container_width=True)
else:
    st.info("No hay suficientes datos iterativos (más de 5 canciones por artista) para evaluar consistencia de artistas.")

st.markdown("---")
st.caption("Desarrollado para RA5: Analítica para la toma de decisiones - Basado en la fuente de Huggingface.")
