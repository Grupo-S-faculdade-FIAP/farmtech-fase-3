"""
Dashboard - Sensores Fazenda

Aplicação Streamlit para monitoramento de sensores agrícolas
com visualização de umidade, pH, nutrientes e sugestões de irrigação
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from db_connection import get_sensor_data
from helpers import (
    calculate_irrigation_suggestion,
    estimate_nutrients,
    get_irrigation_status_color,
    format_metric
)

# ============================================================================
# CONFIGURAÇÃO DA PÁGINA
# ============================================================================
st.set_page_config(
    page_title="Dashboard - Sensores Fazenda",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #2E7D32;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #2E7D32;
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# CACHE DE DADOS
# ============================================================================
@st.cache_data(ttl=300)
def load_data(use_db=True):
    """Carrega dados com cache de 5 minutos"""
    return get_sensor_data(use_database=use_db)


@st.cache_data(ttl=300)
def process_data(df):
    """Processa dados: adiciona sugestões e nutrientes"""
    if df is None or df.empty:
        return None
    
    df_processed = df.copy()
    df_processed['irrigation_suggestion'] = df_processed.apply(
        calculate_irrigation_suggestion, axis=1
    )
    
    nutrient_data = df_processed.apply(estimate_nutrients, axis=1, result_type='expand')
    df_processed = pd.concat([df_processed, nutrient_data], axis=1)
    
    return df_processed


# ============================================================================
# SIDEBAR - CONFIGURAÇÕES
# ============================================================================
st.markdown('<h1 class="main-header">🌾 Dashboard - Monitoramento de Sensores Agrícolas</h1>', 
            unsafe_allow_html=True)

st.sidebar.header("⚙️ Configurações")
use_database = st.sidebar.checkbox(
    "Conectar ao Banco Oracle", 
    value=True,
    help="Marque para usar dados do Oracle, desmarque para usar CSV"
)

st.sidebar.markdown("---")

# Carregar e processar dados
with st.spinner("Carregando dados..."):
    df = load_data(use_db=use_database)

if df is None or df.empty:
    st.error("❌ Erro ao carregar dados. Verifique a conexão ou arquivo CSV.")
    st.stop()

df = process_data(df)

# Indicador de fonte
if use_database:
    st.sidebar.info(
        f"📊 **Oracle Database**\n\n"
        f"Servidor: oracle.fiap.com.br\n"
        f"Registros: {len(df)}"
    )
else:
    st.sidebar.warning(
        f"📁 **Arquivo CSV**\n\n"
        f"Registros: {len(df)}"
    )

st.sidebar.markdown("---")

# Filtros
st.sidebar.subheader("🔍 Filtros")
regions = ['Todas'] + sorted(df['region'].unique().tolist())
selected_region = st.sidebar.selectbox("Região:", regions)

crops = ['Todas'] + sorted(df['crop_type'].unique().tolist())
selected_crop = st.sidebar.selectbox("Tipo de Cultura:", crops)

# Aplicar filtros
filtered_df = df.copy()
if selected_region != 'Todas':
    filtered_df = filtered_df[filtered_df['region'] == selected_region]
if selected_crop != 'Todas':
    filtered_df = filtered_df[filtered_df['crop_type'] == selected_crop]

st.sidebar.markdown("---")
st.sidebar.info(f"📊 Registros filtrados: {len(filtered_df)}")

# ============================================================================
# MÉTRICAS PRINCIPAIS
# ============================================================================
st.header("📊 Métricas Principais")

col1, col2, col3, col4 = st.columns(4)

with col1:
    avg_moisture = filtered_df['soil_moisture_%'].mean()
    st.metric(
        label="💧 Umidade Média do Solo",
        value=f"{avg_moisture:.1f}%"
    )

with col2:
    avg_ph = filtered_df['soil_pH'].mean()
    st.metric(
        label="⚗️ pH Médio do Solo",
        value=f"{avg_ph:.2f}"
    )

with col3:
    avg_temp = filtered_df['temperature_C'].mean()
    st.metric(
        label="🌡️ Temperatura Média",
        value=f"{avg_temp:.1f}°C"
    )

with col4:
    avg_humidity = filtered_df['humidity_%'].mean()
    st.metric(
        label="💨 Umidade do Ar",
        value=f"{avg_humidity:.1f}%"
    )

# ============================================================================
# ESTIMATIVA DE NUTRIENTES
# ============================================================================
st.markdown("### 🧪 Estimativa de Nutrientes (Indicadores Indiretos)")
st.caption("⚠️ Baseado em pH, NDVI, fertilizante e produtividade - não é medição química direta")

col1, col2, col3, col4 = st.columns(4)

with col1:
    p_levels = filtered_df['P_level'].value_counts()
    p_predominante = p_levels.idxmax()
    p_high = len(filtered_df[filtered_df['P_level'] == 'Alto'])
    
    st.metric(
        label="🔬 Fósforo (P)",
        value=p_predominante,
        delta=f"{p_high} com nível Alto"
    )

with col2:
    k_levels = filtered_df['K_level'].value_counts()
    k_predominante = k_levels.idxmax()
    k_high = len(filtered_df[filtered_df['K_level'] == 'Alto'])
    
    st.metric(
        label="🔬 Potássio (K)",
        value=k_predominante,
        delta=f"{k_high} com nível Alto"
    )

with col3:
    p_low = len(filtered_df[filtered_df['P_level'] == 'Baixo'])
    p_med = len(filtered_df[filtered_df['P_level'] == 'Médio'])
    p_high = len(filtered_df[filtered_df['P_level'] == 'Alto'])
    
    st.markdown("**Distribuição P:**")
    st.write(f"🔴 Baixo: {p_low} ({p_low/len(filtered_df)*100:.0f}%)")
    st.write(f"🟡 Médio: {p_med} ({p_med/len(filtered_df)*100:.0f}%)")
    st.write(f"🟢 Alto: {p_high} ({p_high/len(filtered_df)*100:.0f}%)")

with col4:
    k_low = len(filtered_df[filtered_df['K_level'] == 'Baixo'])
    k_med = len(filtered_df[filtered_df['K_level'] == 'Médio'])
    k_high = len(filtered_df[filtered_df['K_level'] == 'Alto'])
    
    st.markdown("**Distribuição K:**")
    st.write(f"🔴 Baixo: {k_low} ({k_low/len(filtered_df)*100:.0f}%)")
    st.write(f"🟡 Médio: {k_med} ({k_med/len(filtered_df)*100:.0f}%)")
    st.write(f"🟢 Alto: {k_high} ({k_high/len(filtered_df)*100:.0f}%)")

# ============================================================================
# ANÁLISE EM ABAS
# ============================================================================
st.header("📈 Análise Detalhada")

tab1, tab2, tab3, tab4 = st.tabs([
    "🌊 Umidade", 
    "⚗️ pH", 
    "🌡️ Temperatura",
    "🔬 Nutrientes"
])

with tab1:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        fig_moisture = px.histogram(
            filtered_df,
            x='soil_moisture_%',
            nbins=30,
            title="Distribuição de Umidade do Solo",
            color_discrete_sequence=['#2196F3']
        )
        fig_moisture.add_vline(x=30, line_dash="dash", line_color="orange")
        st.plotly_chart(fig_moisture, width='stretch')
    
    with col2:
        st.metric("Mínimo", f"{filtered_df['soil_moisture_%'].min():.1f}%")
        st.metric("Máximo", f"{filtered_df['soil_moisture_%'].max():.1f}%")
        st.metric("Mediana", f"{filtered_df['soil_moisture_%'].median():.1f}%")
        st.metric("Desvio Padrão", f"{filtered_df['soil_moisture_%'].std():.1f}%")

with tab2:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        fig_ph = px.box(
            filtered_df,
            x='crop_type',
            y='soil_pH',
            title="pH do Solo por Tipo de Cultura",
            color='crop_type'
        )
        st.plotly_chart(fig_ph, width='stretch')
    
    with col2:
        st.metric("Mínimo", f"{filtered_df['soil_pH'].min():.2f}")
        st.metric("Máximo", f"{filtered_df['soil_pH'].max():.2f}")
        st.metric("Mediana", f"{filtered_df['soil_pH'].median():.2f}")

with tab3:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        fig_temp = px.scatter(
            filtered_df,
            x='temperature_C',
            y='humidity_%',
            color='region',
            size='rainfall_mm',
            title="Temperatura vs Umidade do Ar",
            hover_data=['crop_type']
        )
        st.plotly_chart(fig_temp, width='stretch')
    
    with col2:
        st.metric("Mínimo", f"{filtered_df['temperature_C'].min():.1f}°C")
        st.metric("Máximo", f"{filtered_df['temperature_C'].max():.1f}°C")
        st.metric("Mediana", f"{filtered_df['temperature_C'].median():.1f}°C")

with tab4:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Distribuição de P")
        p_dist = filtered_df['P_level'].value_counts()
        colors_p = {'Baixo': '#ef5350', 'Médio': '#ffa726', 'Alto': '#66bb6a'}
        fig_p = px.pie(
            values=p_dist.values,
            names=p_dist.index,
            title="Níveis de Fósforo",
            color=p_dist.index,
            color_discrete_map=colors_p
        )
        st.plotly_chart(fig_p, width='stretch')
    
    with col2:
        st.subheader("📊 Distribuição de K")
        k_dist = filtered_df['K_level'].value_counts()
        colors_k = {'Baixo': '#ef5350', 'Médio': '#ffa726', 'Alto': '#66bb6a'}
        fig_k = px.pie(
            values=k_dist.values,
            names=k_dist.index,
            title="Níveis de Potássio",
            color=k_dist.index,
            color_discrete_map=colors_k
        )
        st.plotly_chart(fig_k, width='stretch')

# ============================================================================
# IRRIGAÇÃO
# ============================================================================
st.header("💧 Status de Irrigação")

col1, col2 = st.columns(2)

with col1:
    irrig_counts = filtered_df['irrigation_type'].value_counts()
    fig_irrig = px.pie(
        values=irrig_counts.values,
        names=irrig_counts.index,
        title="Tipos de Irrigação"
    )
    st.plotly_chart(fig_irrig, width='stretch')

with col2:
    st.subheader("⚠️ Alertas de Irrigação")
    
    urgent = len(filtered_df[filtered_df['irrigation_suggestion'].str.contains('URGENTE', na=False)])
    moderate = len(filtered_df[filtered_df['irrigation_suggestion'].str.contains('MODERADA|RECOMENDADA', na=False)])
    optimal = len(filtered_df[filtered_df['irrigation_suggestion'].str.contains('NÃO NECESSÁRIA|OPCIONAL', na=False)])
    
    st.metric("🔴 Urgente", urgent)
    st.metric("🟡 Moderada", moderate)
    st.metric("🟢 Ótimo", optimal)

# ============================================================================
# ANÁLISE ADICIONAL
# ============================================================================
st.header("🔬 Análise Avançada")

col1, col2 = st.columns(2)

with col1:
    fig_corr = px.scatter(
        filtered_df,
        x='rainfall_mm',
        y='soil_moisture_%',
        color='irrigation_type',
        title="Precipitação vs Umidade do Solo"
    )
    st.plotly_chart(fig_corr, width='stretch')

with col2:
    fig_ndvi = px.box(
        filtered_df,
        x='crop_type',
        y='NDVI_index',
        color='crop_disease_status',
        title="NDVI por Tipo de Cultura"
    )
    st.plotly_chart(fig_ndvi, width='stretch')

# ============================================================================
# TABELA DE DADOS
# ============================================================================
st.header("📋 Dados Detalhados")

with st.expander("Ver tabela completa de fazendas"):
    display_cols = [
        'farm_id', 'region', 'crop_type', 'soil_moisture_%', 'soil_pH',
        'temperature_C', 'humidity_%', 'P_level', 'K_level', 'irrigation_suggestion'
    ]
    
    st.dataframe(
        filtered_df[display_cols].head(50),
        width='stretch'
    )

# ============================================================================
# RODAPÉ
# ============================================================================
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666;">
    <p>Dashboard - Sensores Fazenda | FIAP 2024</p>
    <p>Dados atualizados automaticamente a cada 5 minutos</p>
</div>
""", unsafe_allow_html=True)
