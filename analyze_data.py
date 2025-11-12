"""
Script de análise de dados - Exemplos de uso
Demonstra como trabalhar com os dados dos sensores
"""

import pandas as pd
import numpy as np

def load_and_explore_data():
    """Carrega e explora os dados básicos"""
    print("=" * 70)
    print("ANÁLISE EXPLORATÓRIA DOS DADOS DE SENSORES")
    print("=" * 70)
    
    # Carregar dados
    df = pd.read_csv('sensores_fazenda.csv')
    
    print(f"\n📊 Total de registros: {len(df)}")
    print(f"📊 Total de colunas: {len(df.columns)}")
    print(f"\n📋 Colunas disponíveis:")
    for i, col in enumerate(df.columns, 1):
        print(f"   {i:2}. {col}")
    
    # Informações básicas
    print(f"\n🌾 Culturas monitoradas:")
    for crop, count in df['crop_type'].value_counts().items():
        print(f"   - {crop}: {count} fazendas")
    
    print(f"\n🌍 Regiões:")
    for region, count in df['region'].value_counts().items():
        print(f"   - {region}: {count} fazendas")
    
    print(f"\n💧 Tipos de irrigação:")
    for irrigation, count in df['irrigation_type'].value_counts().items():
        print(f"   - {irrigation}: {count} fazendas")
    
    return df

def analyze_soil_conditions(df):
    """Analisa condições do solo"""
    print("\n" + "=" * 70)
    print("ANÁLISE DE CONDIÇÕES DO SOLO")
    print("=" * 70)
    
    print(f"\n💧 UMIDADE DO SOLO:")
    print(f"   Média: {df['soil_moisture_%'].mean():.2f}%")
    print(f"   Mínimo: {df['soil_moisture_%'].min():.2f}%")
    print(f"   Máximo: {df['soil_moisture_%'].max():.2f}%")
    print(f"   Desvio padrão: {df['soil_moisture_%'].std():.2f}%")
    
    # Classificação de umidade
    dry_soil = len(df[df['soil_moisture_%'] < 20])
    moderate_soil = len(df[(df['soil_moisture_%'] >= 20) & (df['soil_moisture_%'] < 40)])
    wet_soil = len(df[df['soil_moisture_%'] >= 40])
    
    print(f"\n   Distribuição:")
    print(f"   🔴 Solo seco (< 20%): {dry_soil} ({dry_soil/len(df)*100:.1f}%)")
    print(f"   🟡 Solo moderado (20-40%): {moderate_soil} ({moderate_soil/len(df)*100:.1f}%)")
    print(f"   🟢 Solo úmido (> 40%): {wet_soil} ({wet_soil/len(df)*100:.1f}%)")
    
    print(f"\n⚗️ pH DO SOLO:")
    print(f"   Média: {df['soil_pH'].mean():.2f}")
    print(f"   Mínimo: {df['soil_pH'].min():.2f}")
    print(f"   Máximo: {df['soil_pH'].max():.2f}")
    
    # Classificação de pH
    acidic = len(df[df['soil_pH'] < 6.0])
    neutral = len(df[(df['soil_pH'] >= 6.0) & (df['soil_pH'] <= 7.5)])
    alkaline = len(df[df['soil_pH'] > 7.5])
    
    print(f"\n   Classificação:")
    print(f"   🔴 Ácido (< 6.0): {acidic} ({acidic/len(df)*100:.1f}%)")
    print(f"   🟢 Neutro (6.0-7.5): {neutral} ({neutral/len(df)*100:.1f}%)")
    print(f"   🔵 Alcalino (> 7.5): {alkaline} ({alkaline/len(df)*100:.1f}%)")

def analyze_climate(df):
    """Analisa condições climáticas"""
    print("\n" + "=" * 70)
    print("ANÁLISE DE CONDIÇÕES CLIMÁTICAS")
    print("=" * 70)
    
    print(f"\n🌡️ TEMPERATURA:")
    print(f"   Média: {df['temperature_C'].mean():.2f}°C")
    print(f"   Mínimo: {df['temperature_C'].min():.2f}°C")
    print(f"   Máximo: {df['temperature_C'].max():.2f}°C")
    
    print(f"\n🌧️ PRECIPITAÇÃO:")
    print(f"   Média: {df['rainfall_mm'].mean():.2f} mm")
    print(f"   Mínimo: {df['rainfall_mm'].min():.2f} mm")
    print(f"   Máximo: {df['rainfall_mm'].max():.2f} mm")
    
    print(f"\n💨 UMIDADE DO AR:")
    print(f"   Média: {df['humidity_%'].mean():.2f}%")
    print(f"   Mínimo: {df['humidity_%'].min():.2f}%")
    print(f"   Máximo: {df['humidity_%'].max():.2f}%")
    
    print(f"\n☀️ HORAS DE SOL:")
    print(f"   Média: {df['sunlight_hours'].mean():.2f} horas/dia")
    print(f"   Mínimo: {df['sunlight_hours'].min():.2f} horas/dia")
    print(f"   Máximo: {df['sunlight_hours'].max():.2f} horas/dia")

def analyze_productivity(df):
    """Analisa produtividade"""
    print("\n" + "=" * 70)
    print("ANÁLISE DE PRODUTIVIDADE")
    print("=" * 70)
    
    print(f"\n🌾 PRODUTIVIDADE GERAL:")
    print(f"   Média: {df['yield_kg_per_hectare'].mean():.2f} kg/ha")
    print(f"   Mínimo: {df['yield_kg_per_hectare'].min():.2f} kg/ha")
    print(f"   Máximo: {df['yield_kg_per_hectare'].max():.2f} kg/ha")
    
    print(f"\n🌾 PRODUTIVIDADE POR CULTURA:")
    productivity_by_crop = df.groupby('crop_type')['yield_kg_per_hectare'].agg(['mean', 'count'])
    for crop in productivity_by_crop.index:
        mean_yield = productivity_by_crop.loc[crop, 'mean']
        count = productivity_by_crop.loc[crop, 'count']
        print(f"   {crop:10} - {mean_yield:7.2f} kg/ha (n={count})")
    
    print(f"\n💧 PRODUTIVIDADE POR TIPO DE IRRIGAÇÃO:")
    productivity_by_irrigation = df.groupby('irrigation_type')['yield_kg_per_hectare'].agg(['mean', 'count'])
    for irrigation in productivity_by_irrigation.index:
        mean_yield = productivity_by_irrigation.loc[irrigation, 'mean']
        count = productivity_by_irrigation.loc[irrigation, 'count']
        print(f"   {irrigation:10} - {mean_yield:7.2f} kg/ha (n={count})")

def identify_irrigation_needs(df):
    """Identifica necessidades de irrigação"""
    print("\n" + "=" * 70)
    print("IDENTIFICAÇÃO DE NECESSIDADES DE IRRIGAÇÃO")
    print("=" * 70)
    
    # Critérios de necessidade de irrigação
    urgent = df[(df['soil_moisture_%'] < 20) & (df['rainfall_mm'] < 50)]
    moderate = df[(df['soil_moisture_%'] < 30) & (df['rainfall_mm'] < 100)]
    
    print(f"\n🔴 IRRIGAÇÃO URGENTE ({len(urgent)} fazendas):")
    if len(urgent) > 0:
        for _, row in urgent.head(5).iterrows():
            print(f"   - {row['farm_id']} ({row['crop_type']}): "
                  f"Umidade {row['soil_moisture_%']:.1f}%, "
                  f"Chuva {row['rainfall_mm']:.1f}mm")
        if len(urgent) > 5:
            print(f"   ... e mais {len(urgent) - 5} fazendas")
    else:
        print("   ✓ Nenhuma fazenda necessita irrigação urgente")
    
    print(f"\n🟡 IRRIGAÇÃO MODERADA ({len(moderate)} fazendas):")
    if len(moderate) > 0:
        print(f"   {len(moderate)} fazendas necessitam atenção")
    else:
        print("   ✓ Todas as fazendas estão bem irrigadas")

def analyze_crop_health(df):
    """Analisa saúde das culturas"""
    print("\n" + "=" * 70)
    print("ANÁLISE DE SAÚDE DAS CULTURAS")
    print("=" * 70)
    
    print(f"\n🌱 ÍNDICE NDVI:")
    print(f"   Média: {df['NDVI_index'].mean():.3f}")
    print(f"   Mínimo: {df['NDVI_index'].min():.3f}")
    print(f"   Máximo: {df['NDVI_index'].max():.3f}")
    
    # Classificação NDVI
    poor_health = len(df[df['NDVI_index'] < 0.4])
    moderate_health = len(df[(df['NDVI_index'] >= 0.4) & (df['NDVI_index'] < 0.6)])
    good_health = len(df[df['NDVI_index'] >= 0.6])
    
    print(f"\n   Classificação:")
    print(f"   🔴 Baixa vegetação (< 0.4): {poor_health} ({poor_health/len(df)*100:.1f}%)")
    print(f"   🟡 Vegetação moderada (0.4-0.6): {moderate_health} ({moderate_health/len(df)*100:.1f}%)")
    print(f"   🟢 Vegetação saudável (> 0.6): {good_health} ({good_health/len(df)*100:.1f}%)")
    
    print(f"\n🦠 STATUS DE DOENÇAS:")
    disease_counts = df['crop_disease_status'].value_counts()
    for status, count in disease_counts.items():
        print(f"   {status}: {count} ({count/len(df)*100:.1f}%)")

def generate_recommendations(df):
    """Gera recomendações baseadas nos dados"""
    print("\n" + "=" * 70)
    print("RECOMENDAÇÕES GERAIS")
    print("=" * 70)
    
    # Top 5 fazendas que precisam de atenção
    print("\n🚨 TOP 5 FAZENDAS QUE NECESSITAM ATENÇÃO:")
    
    # Calcular score de risco (quanto maior, mais atenção necessária)
    df_copy = df.copy()
    df_copy['risk_score'] = (
        (100 - df_copy['soil_moisture_%']) * 0.3 +  # Baixa umidade
        (100 - df_copy['rainfall_mm'] / 3) * 0.2 +  # Baixa chuva
        (df_copy['temperature_C'] - 15) * 0.2 +      # Alta temperatura
        (1 - df_copy['NDVI_index']) * 100 * 0.3      # Baixo NDVI
    )
    
    top_risk = df_copy.nlargest(5, 'risk_score')
    for i, (_, row) in enumerate(top_risk.iterrows(), 1):
        print(f"\n   {i}. {row['farm_id']} - {row['crop_type']} ({row['region']})")
        print(f"      Umidade: {row['soil_moisture_%']:.1f}%")
        print(f"      Irrigação atual: {row['irrigation_type']}")
        print(f"      NDVI: {row['NDVI_index']:.2f}")
        print(f"      Recomendação: Verificar sistema de irrigação urgentemente")
    
    print("\n" + "=" * 70)

def main():
    """Função principal"""
    try:
        # Carregar e explorar dados
        df = load_and_explore_data()
        
        # Análises
        analyze_soil_conditions(df)
        analyze_climate(df)
        analyze_productivity(df)
        identify_irrigation_needs(df)
        analyze_crop_health(df)
        generate_recommendations(df)
        
        print("\n" + "=" * 70)
        print("✓ ANÁLISE CONCLUÍDA")
        print("=" * 70)
        print("\nPara visualizações interativas, execute o dashboard:")
        print("   streamlit run app.py")
        print("\n")
        
    except FileNotFoundError:
        print("❌ Erro: Arquivo 'sensores_fazenda.csv' não encontrado")
    except Exception as e:
        print(f"❌ Erro inesperado: {e}")

if __name__ == "__main__":
    main()
