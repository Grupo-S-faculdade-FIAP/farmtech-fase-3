import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from db_connection import get_sensor_data
import numpy as np

# Configuração da página
st.set_page_config(
    page_title="Dashboard - Sensores Fazenda",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilo customizado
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

@st.cache_data(ttl=300)  # Cache por 5 minutos
def load_data(use_db=True):
    """Carrega dados do banco ou CSV"""
    return get_sensor_data(use_database=use_db)

def calculate_irrigation_suggestion(row):
    """
    Calcula sugestões de irrigação baseadas em múltiplos fatores
    """
    moisture = row['soil_moisture_%']
    rainfall = row['rainfall_mm']
    humidity = row['humidity_%']
    temperature = row['temperature_C']
    
    # Lógica de sugestão
    if moisture < 20:
        if rainfall < 50:
            return "🔴 Irrigação URGENTE - Solo muito seco e baixa chuva"
        else:
            return "🟡 Irrigação MODERADA - Aguardar chuva recente"
    elif moisture < 30:
        if temperature > 30 and humidity < 50:
            return "🟡 Irrigação RECOMENDADA - Clima quente e seco"
        elif rainfall < 100:
            return "🟡 Irrigação MODERADA - Umidade baixa"
        else:
            return "🟢 Irrigação OPCIONAL - Monitorar"
    elif moisture < 40:
        if temperature > 32 and rainfall < 50:
            return "🟡 Irrigação PREVENTIVA - Condições de evaporação alta"
        else:
            return "🟢 NÃO NECESSÁRIA - Solo adequado"
    else:
        return "🟢 NÃO NECESSÁRIA - Solo bem irrigado"

def estimate_nutrients(row):
    """
    Estima níveis de P (Fósforo) e K (Potássio) baseado em indicadores indiretos
    
    Indicadores considerados:
    - pH do solo (principal fator)
    - NDVI (saúde da planta, indica disponibilidade de nutrientes)
    - Tipo de fertilizante usado
    - Produtividade (yield)
    
    Retorna: dict com níveis estimados (Baixo, Médio, Alto)
    """
    ph = row['soil_pH']
    ndvi = row['NDVI_index']
    fertilizer = row['fertilizer_type']
    yield_value = row['yield_kg_per_hectare']
    
    # Score base do pH (pH ideal: 6.0-7.0)
    if ph < 5.5:
        ph_score = 1  # Ácido - baixa disponibilidade
    elif 5.5 <= ph <= 7.0:
        ph_score = 3  # Ideal - boa disponibilidade
    elif 7.0 < ph <= 7.5:
        ph_score = 2  # Levemente alcalino - disponibilidade moderada
    else:
        ph_score = 1  # Muito alcalino - baixa disponibilidade
    
    # Score do NDVI (saúde da planta indica nutrientes)
    if ndvi < 0.4:
        ndvi_score = 1  # Baixa vegetação - possível deficiência
    elif 0.4 <= ndvi < 0.6:
        ndvi_score = 2  # Moderada
    else:
        ndvi_score = 3  # Alta - boa nutrição
    
    # Score do fertilizante
    fert_score = {
        'Inorganic': 3,  # Fertilizante químico - alto P e K
        'Mixed': 2,      # Misto - moderado
        'Organic': 1     # Orgânico - liberação lenta, pode ser baixo
    }.get(fertilizer, 2)
    
    # Score da produtividade (indicador indireto)
    avg_yield = 4000  # Média aproximada
    if yield_value < avg_yield * 0.7:
        yield_score = 1
    elif yield_value < avg_yield * 1.2:
        yield_score = 2
    else:
        yield_score = 3
    
    # Calcular score final (pH tem peso maior)
    p_score = (ph_score * 0.4 + ndvi_score * 0.3 + fert_score * 0.2 + yield_score * 0.1)
    k_score = (ph_score * 0.4 + ndvi_score * 0.25 + fert_score * 0.25 + yield_score * 0.1)
    
    # Classificar P e K
    def classify(score):
        if score < 1.7:
            return 'Baixo', '🔴'
        elif score < 2.3:
            return 'Médio', '🟡'
        else:
            return 'Alto', '🟢'
    
    p_level, p_icon = classify(p_score)
    k_level, k_icon = classify(k_score)
    
    return {
        'P_level': p_level,
        'P_icon': p_icon,
        'P_score': round(p_score, 2),
        'K_level': k_level,
        'K_icon': k_icon,
        'K_score': round(k_score, 2)
    }

def get_irrigation_status_color(irrigation_type):
    """Retorna cor baseada no tipo de irrigação"""
    colors = {
        'Drip': '#4CAF50',
        'Sprinkler': '#2196F3',
        'Manual': '#FF9800',
        'None': '#F44336'
    }
    return colors.get(irrigation_type, '#9E9E9E')

# Título Principal
st.markdown('<h1 class="main-header">🌾 Dashboard - Monitoramento de Sensores Agrícolas</h1>', unsafe_allow_html=True)

# Sidebar - Controles
st.sidebar.header("⚙️ Configurações")
use_database = st.sidebar.checkbox("Conectar ao Banco Oracle", value=True, 
                                    help="Marque para usar dados do Oracle, desmarque para usar CSV")
st.sidebar.markdown("---")

# Carregar dados
with st.spinner("Carregando dados..."):
    df = load_data(use_db=use_database)

if df is None or df.empty:
    st.error("❌ Erro ao carregar dados. Verifique a conexão ou o arquivo CSV.")
    st.stop()

# Indicador de fonte de dados
if use_database:
    st.sidebar.info(f"📊 Conectado ao Oracle Database\noracle.fiap.com.br:1521/ORCL\n\n**Registros:** {len(df)}")
else:
    st.sidebar.warning(f"📁 Usando dados do arquivo CSV\n\n**Registros:** {len(df)}")

st.sidebar.markdown("---")
df['irrigation_suggestion'] = df.apply(calculate_irrigation_suggestion, axis=1)

# Aplicar estimativas de nutrientes (P e K)
nutrient_data = df.apply(estimate_nutrients, axis=1, result_type='expand')
df = pd.concat([df, nutrient_data], axis=1)

# Filtros na Sidebar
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
st.sidebar.info(f"📊 **Total de registros:** {len(filtered_df)}")

# Métricas Principais
st.header("📊 Métricas Principais")

# Primeira linha - 4 métricas principais
col1, col2, col3, col4 = st.columns(4)

with col1:
    avg_moisture = filtered_df['soil_moisture_%'].mean()
    st.metric(
        label="💧 Umidade Média do Solo",
        value=f"{avg_moisture:.1f}%",
        delta=f"{avg_moisture - df['soil_moisture_%'].mean():.1f}%" if selected_region != 'Todas' or selected_crop != 'Todas' else None
    )

with col2:
    avg_ph = filtered_df['soil_pH'].mean()
    st.metric(
        label="⚗️ pH Médio do Solo",
        value=f"{avg_ph:.2f}",
        delta=f"{avg_ph - df['soil_pH'].mean():.2f}" if selected_region != 'Todas' or selected_crop != 'Todas' else None
    )

with col3:
    avg_temp = filtered_df['temperature_C'].mean()
    st.metric(
        label="🌡️ Temperatura Média",
        value=f"{avg_temp:.1f}°C",
        delta=f"{avg_temp - df['temperature_C'].mean():.1f}°C" if selected_region != 'Todas' or selected_crop != 'Todas' else None
    )

with col4:
    avg_humidity = filtered_df['humidity_%'].mean()
    st.metric(
        label="💨 Umidade do Ar",
        value=f"{avg_humidity:.1f}%",
        delta=f"{avg_humidity - df['humidity_%'].mean():.1f}%" if selected_region != 'Todas' or selected_crop != 'Todas' else None
    )

# Segunda linha - Estimativas de Nutrientes P e K
st.markdown("### 🧪 Estimativa de Nutrientes (Indicadores Indiretos)")
st.caption("⚠️ Valores estimados baseados em pH, NDVI, tipo de fertilizante e produtividade - não são medições químicas diretas")

col1, col2, col3, col4 = st.columns(4)

with col1:
    p_low = len(filtered_df[filtered_df['P_level'] == 'Baixo'])
    p_med = len(filtered_df[filtered_df['P_level'] == 'Médio'])
    p_high = len(filtered_df[filtered_df['P_level'] == 'Alto'])
    
    st.metric(
        label="🔬 Fósforo (P) - Predominante",
        value=f"{max([('Baixo', p_low), ('Médio', p_med), ('Alto', p_high)], key=lambda x: x[1])[0]}",
        delta=f"{p_high} fazendas com P Alto"
    )

with col2:
    k_low = len(filtered_df[filtered_df['K_level'] == 'Baixo'])
    k_med = len(filtered_df[filtered_df['K_level'] == 'Médio'])
    k_high = len(filtered_df[filtered_df['K_level'] == 'Alto'])
    
    st.metric(
        label="🔬 Potássio (K) - Predominante",
        value=f"{max([('Baixo', k_low), ('Médio', k_med), ('Alto', k_high)], key=lambda x: x[1])[0]}",
        delta=f"{k_high} fazendas com K Alto"
    )

with col3:
    # Distribuição P
    st.markdown("**Distribuição P:**")
    st.write(f"🔴 Baixo: {p_low} ({p_low/len(filtered_df)*100:.1f}%)")
    st.write(f"🟡 Médio: {p_med} ({p_med/len(filtered_df)*100:.1f}%)")
    st.write(f"🟢 Alto: {p_high} ({p_high/len(filtered_df)*100:.1f}%)")

with col4:
    # Distribuição K
    st.markdown("**Distribuição K:**")
    st.write(f"🔴 Baixo: {k_low} ({k_low/len(filtered_df)*100:.1f}%)")
    st.write(f"🟡 Médio: {k_med} ({k_med/len(filtered_df)*100:.1f}%)")
    st.write(f"🟢 Alto: {k_high} ({k_high/len(filtered_df)*100:.1f}%)")

# Seção 1: Níveis de Umidade, pH, P, K
st.header("📈 Análise de Parâmetros do Solo")

tab1, tab2, tab3, tab4 = st.tabs(["🌊 Umidade do Solo", "⚗️ pH do Solo", "🌡️ Temperatura", "🔬 Nutrientes P & K"])

with tab1:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Gráfico de distribuição de umidade
        fig_moisture = px.histogram(
            filtered_df,
            x='soil_moisture_%',
            nbins=30,
            title="Distribuição de Umidade do Solo (%)",
            labels={'soil_moisture_%': 'Umidade do Solo (%)'},
            color_discrete_sequence=['#2196F3']
        )
        fig_moisture.add_vline(x=30, line_dash="dash", line_color="orange", 
                              annotation_text="Limite Ideal (30%)")
        st.plotly_chart(fig_moisture, width='stretch')
    
    with col2:
        # Estatísticas de umidade
        st.subheader("📊 Estatísticas")
        st.metric("Mínimo", f"{filtered_df['soil_moisture_%'].min():.1f}%")
        st.metric("Máximo", f"{filtered_df['soil_moisture_%'].max():.1f}%")
        st.metric("Mediana", f"{filtered_df['soil_moisture_%'].median():.1f}%")
        st.metric("Desvio Padrão", f"{filtered_df['soil_moisture_%'].std():.1f}%")

with tab2:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Gráfico de pH
        fig_ph = px.box(
            filtered_df,
            x='crop_type',
            y='soil_pH',
            title="pH do Solo por Tipo de Cultura",
            labels={'soil_pH': 'pH do Solo', 'crop_type': 'Cultura'},
            color='crop_type'
        )
        fig_ph.add_hline(y=6.5, line_dash="dash", line_color="green", 
                        annotation_text="pH Neutro (6.5-7.0)")
        st.plotly_chart(fig_ph, width='stretch')
    
    with col2:
        st.subheader("📊 Estatísticas")
        st.metric("Mínimo", f"{filtered_df['soil_pH'].min():.2f}")
        st.metric("Máximo", f"{filtered_df['soil_pH'].max():.2f}")
        st.metric("Mediana", f"{filtered_df['soil_pH'].median():.2f}")
        
        # Classificação de pH
        acidic = len(filtered_df[filtered_df['soil_pH'] < 6.0])
        neutral = len(filtered_df[(filtered_df['soil_pH'] >= 6.0) & (filtered_df['soil_pH'] <= 7.5)])
        alkaline = len(filtered_df[filtered_df['soil_pH'] > 7.5])
        
        st.markdown("**Classificação:**")
        st.write(f"🔴 Ácido (< 6.0): {acidic}")
        st.write(f"🟢 Neutro (6.0-7.5): {neutral}")
        st.write(f"🔵 Alcalino (> 7.5): {alkaline}")

with tab3:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Gráfico de temperatura
        fig_temp = px.scatter(
            filtered_df,
            x='temperature_C',
            y='humidity_%',
            color='region',
            size='rainfall_mm',
            title="Relação Temperatura vs Umidade do Ar",
            labels={
                'temperature_C': 'Temperatura (°C)',
                'humidity_%': 'Umidade do Ar (%)',
                'rainfall_mm': 'Precipitação (mm)'
            },
            hover_data=['crop_type', 'farm_id']
        )
        st.plotly_chart(fig_temp, width='stretch')
    
    with col2:
        st.subheader("📊 Estatísticas")
        st.metric("Mínimo", f"{filtered_df['temperature_C'].min():.1f}°C")
        st.metric("Máximo", f"{filtered_df['temperature_C'].max():.1f}°C")
        st.metric("Mediana", f"{filtered_df['temperature_C'].median():.1f}°C")

with tab4:
    st.markdown("""
    ### 🔬 Estimativa de Níveis de Fósforo (P) e Potássio (K)
    
    **⚠️ IMPORTANTE:** Estes valores são **estimativas qualitativas** baseadas em indicadores indiretos:
    - **pH do Solo** (principal fator - pH 6.0-7.0 é ideal para disponibilidade)
    - **Índice NDVI** (saúde da planta indica nutrição adequada)
    - **Tipo de Fertilizante** (inorgânico tende a ter mais P e K)
    - **Produtividade** (alto yield pode indicar boa nutrição)
    
    **Não são medições químicas diretas!** Use como indicador para priorizar análises laboratoriais.
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Gráfico de Fósforo
        st.subheader("📊 Fósforo (P)")
        
        p_distribution = filtered_df['P_level'].value_counts()
        colors_p = {'Baixo': '#ef5350', 'Médio': '#ffa726', 'Alto': '#66bb6a'}
        
        fig_p = px.pie(
            values=p_distribution.values,
            names=p_distribution.index,
            title="Distribuição de Níveis de Fósforo (Estimado)",
            color=p_distribution.index,
            color_discrete_map=colors_p
        )
        st.plotly_chart(fig_p, width='stretch')
        
        # Relação P com pH
        fig_p_ph = px.scatter(
            filtered_df,
            x='soil_pH',
            y='NDVI_index',
            color='P_level',
            size='yield_kg_per_hectare',
            title="Relação: pH vs NDVI (colorido por nível de P)",
            labels={'soil_pH': 'pH do Solo', 'NDVI_index': 'Índice NDVI'},
            color_discrete_map=colors_p,
            hover_data=['farm_id', 'crop_type', 'fertilizer_type']
        )
        fig_p_ph.add_vline(x=6.0, line_dash="dash", line_color="gray", annotation_text="pH 6.0")
        fig_p_ph.add_vline(x=7.0, line_dash="dash", line_color="gray", annotation_text="pH 7.0")
        st.plotly_chart(fig_p_ph, width='stretch')
        
        # Estatísticas P
        st.markdown("**Fazendas por Nível:**")
        for level in ['Alto', 'Médio', 'Baixo']:
            count = len(filtered_df[filtered_df['P_level'] == level])
            pct = (count / len(filtered_df) * 100) if len(filtered_df) > 0 else 0
            icon = '🟢' if level == 'Alto' else ('🟡' if level == 'Médio' else '🔴')
            st.write(f"{icon} **{level}:** {count} fazendas ({pct:.1f}%)")
    
    with col2:
        # Gráfico de Potássio
        st.subheader("📊 Potássio (K)")
        
        k_distribution = filtered_df['K_level'].value_counts()
        colors_k = {'Baixo': '#ef5350', 'Médio': '#ffa726', 'Alto': '#66bb6a'}
        
        fig_k = px.pie(
            values=k_distribution.values,
            names=k_distribution.index,
            title="Distribuição de Níveis de Potássio (Estimado)",
            color=k_distribution.index,
            color_discrete_map=colors_k
        )
        st.plotly_chart(fig_k, width='stretch')
        
        # K por tipo de cultura
        k_by_crop = filtered_df.groupby('crop_type')['K_level'].value_counts().unstack(fill_value=0)
        fig_k_crop = px.bar(
            k_by_crop,
            title="Níveis de K por Tipo de Cultura",
            labels={'value': 'Número de Fazendas', 'crop_type': 'Cultura'},
            color_discrete_map=colors_k,
            barmode='group'
        )
        st.plotly_chart(fig_k_crop, width='stretch')
        
        # Estatísticas K
        st.markdown("**Fazendas por Nível:**")
        for level in ['Alto', 'Médio', 'Baixo']:
            count = len(filtered_df[filtered_df['K_level'] == level])
            pct = (count / len(filtered_df) * 100) if len(filtered_df) > 0 else 0
            icon = '🟢' if level == 'Alto' else ('🟡' if level == 'Médio' else '🔴')
            st.write(f"{icon} **{level}:** {count} fazendas ({pct:.1f}%)")
    
    # Tabela com fazendas que precisam atenção (P e K baixos)
    st.markdown("---")
    st.subheader("⚠️ Fazendas com Possível Deficiência de Nutrientes")
    
    low_nutrients = filtered_df[
        (filtered_df['P_level'] == 'Baixo') | (filtered_df['K_level'] == 'Baixo')
    ][['farm_id', 'region', 'crop_type', 'soil_pH', 'NDVI_index', 
       'P_level', 'P_icon', 'K_level', 'K_icon', 'fertilizer_type', 'yield_kg_per_hectare']]
    
    if len(low_nutrients) > 0:
        low_nutrients['Nutrientes'] = low_nutrients.apply(
            lambda x: f"{x['P_icon']} P: {x['P_level']} | {x['K_icon']} K: {x['K_level']}", axis=1
        )
        
        display_df = low_nutrients[['farm_id', 'crop_type', 'soil_pH', 'NDVI_index', 
                                     'Nutrientes', 'fertilizer_type', 'yield_kg_per_hectare']].head(15)
        
        st.dataframe(display_df, width='stretch')
        st.caption(f"Total de {len(low_nutrients)} fazendas com P ou K baixo. Recomenda-se análise química do solo.")
    else:
        st.success("✅ Nenhuma fazenda com deficiência estimada de P ou K!")
    
    # Recomendações
    st.markdown("---")
    st.info("""
    **💡 Recomendações para Melhorar P e K:**
    
    **Para P Baixo:**
    - Verificar e corrigir pH do solo (ideal: 6.0-7.0)
    - Aplicar fertilizantes fosfatados (superfosfato, MAP)
    - Matéria orgânica ajuda na disponibilidade
    
    **Para K Baixo:**
    - Aplicar cloreto de potássio (KCl) ou sulfato de potássio
    - Evitar solos muito ácidos ou alcalinos
    - Considerar adubação verde com leguminosas
    
    **⚠️ Sempre realizar análise química laboratorial antes de aplicar fertilizantes!**
    """)

# Seção 2: Status de Irrigação
st.header("💧 Status de Irrigação")

col1, col2 = st.columns([1, 1])

with col1:
    # Gráfico de pizza - Tipos de irrigação
    irrigation_counts = filtered_df['irrigation_type'].value_counts()
    fig_irrigation = px.pie(
        values=irrigation_counts.values,
        names=irrigation_counts.index,
        title="Distribuição de Tipos de Irrigação",
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    st.plotly_chart(fig_irrigation, width='stretch')

with col2:
    # Eficiência por tipo de irrigação
    irrigation_efficiency = filtered_df.groupby('irrigation_type').agg({
        'yield_kg_per_hectare': 'mean',
        'soil_moisture_%': 'mean'
    }).round(2)
    
    fig_efficiency = go.Figure()
    fig_efficiency.add_trace(go.Bar(
        name='Produtividade (kg/ha)',
        x=irrigation_efficiency.index,
        y=irrigation_efficiency['yield_kg_per_hectare'],
        marker_color='lightblue'
    ))
    fig_efficiency.update_layout(
        title="Produtividade Média por Tipo de Irrigação",
        xaxis_title="Tipo de Irrigação",
        yaxis_title="Produtividade (kg/ha)"
    )
    st.plotly_chart(fig_efficiency, width='stretch')

# Tabela de status de irrigação
st.subheader("📋 Status Detalhado de Irrigação")
status_df = filtered_df[['farm_id', 'region', 'crop_type', 'irrigation_type', 
                          'soil_moisture_%', 'rainfall_mm']].head(10)
st.dataframe(status_df, width='stretch')

# Seção 3: Sugestões de Irrigação Baseadas em Clima
st.header("🌦️ Sugestões de Irrigação Baseadas em Clima")

col1, col2 = st.columns([2, 1])

with col1:
    # Mostrar sugestões
    st.subheader("💡 Análise de Sugestões")
    
    suggestion_counts = filtered_df['irrigation_suggestion'].value_counts()
    
    fig_suggestions = px.bar(
        x=suggestion_counts.index,
        y=suggestion_counts.values,
        title="Distribuição de Sugestões de Irrigação",
        labels={'x': 'Sugestão', 'y': 'Quantidade de Fazendas'},
        color=suggestion_counts.values,
        color_continuous_scale='RdYlGn_r'
    )
    st.plotly_chart(fig_suggestions, width='stretch')

with col2:
    st.subheader("⚠️ Alertas Prioritários")
    
    urgent = len(filtered_df[filtered_df['irrigation_suggestion'].str.contains('URGENTE', na=False)])
    moderate = len(filtered_df[filtered_df['irrigation_suggestion'].str.contains('MODERADA|RECOMENDADA', na=False)])
    optional = len(filtered_df[filtered_df['irrigation_suggestion'].str.contains('NÃO NECESSÁRIA|OPCIONAL', na=False)])
    
    st.metric("🔴 Urgente", urgent)
    st.metric("🟡 Moderada", moderate)
    st.metric("🟢 Não Necessária", optional)
    
    # Porcentagem
    if len(filtered_df) > 0:
        urgent_pct = (urgent / len(filtered_df)) * 100
        st.progress(urgent_pct / 100)
        st.caption(f"{urgent_pct:.1f}% das fazendas necessitam irrigação urgente")

# Tabela detalhada de sugestões
st.subheader("📊 Sugestões Detalhadas por Fazenda")

# Ordenar por prioridade (urgente primeiro)
priority_df = filtered_df[['farm_id', 'region', 'crop_type', 'soil_moisture_%', 
                           'rainfall_mm', 'temperature_C', 'humidity_%', 
                           'irrigation_type', 'irrigation_suggestion']].copy()

priority_df['priority'] = priority_df['irrigation_suggestion'].apply(
    lambda x: 0 if 'URGENTE' in x else (1 if 'MODERADA' in x or 'RECOMENDADA' in x else 2)
)
priority_df = priority_df.sort_values('priority').drop('priority', axis=1)

# Colorir linhas baseado na sugestão
def highlight_suggestions(row):
    if 'URGENTE' in row['irrigation_suggestion']:
        return ['background-color: #ffebee'] * len(row)
    elif 'MODERADA' in row['irrigation_suggestion'] or 'RECOMENDADA' in row['irrigation_suggestion']:
        return ['background-color: #fff9c4'] * len(row)
    else:
        return ['background-color: #e8f5e9'] * len(row)

st.dataframe(
    priority_df.head(20).style.apply(highlight_suggestions, axis=1),
    width='stretch'
)

# Seção de Análise Adicional
st.header("🔬 Análise Avançada")

col1, col2 = st.columns(2)

with col1:
    # Correlação entre variáveis
    st.subheader("📉 Correlação: Umidade vs Precipitação")
    fig_corr = px.scatter(
        filtered_df,
        x='rainfall_mm',
        y='soil_moisture_%',
        color='irrigation_type',
        title="Relação entre Precipitação e Umidade do Solo",
        labels={
            'rainfall_mm': 'Precipitação (mm)',
            'soil_moisture_%': 'Umidade do Solo (%)'
        }
    )
    st.plotly_chart(fig_corr, width='stretch')

with col2:
    # NDVI e saúde das culturas
    st.subheader("🌱 Índice NDVI por Cultura")
    fig_ndvi = px.box(
        filtered_df,
        x='crop_type',
        y='NDVI_index',
        color='crop_disease_status',
        title="NDVI Index (Saúde da Cultura)",
        labels={
            'NDVI_index': 'Índice NDVI',
            'crop_type': 'Tipo de Cultura',
            'crop_disease_status': 'Status de Doença'
        }
    )
    st.plotly_chart(fig_ndvi, width='stretch')

# Rodapé
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>🌾 Dashboard de Monitoramento Agrícola - FIAP | Desenvolvido com Streamlit</p>
        <p>Dados: {}</p>
    </div>
""".format("Banco de Dados Oracle" if use_database else "Arquivo CSV"), unsafe_allow_html=True)
