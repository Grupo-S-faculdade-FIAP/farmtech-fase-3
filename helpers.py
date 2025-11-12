"""
helpers.py - Funções utilitárias para o dashboard

Contém:
- Cálculo de sugestões de irrigação
- Estimação de nutrientes (P e K)
- Funções de mapeamento de cores
"""

from typing import Dict, Tuple


def calculate_irrigation_suggestion(row: dict) -> str:
    """
    Calcula sugestões de irrigação baseadas em múltiplos fatores
    
    Args:
        row: Dicionário com dados da fazenda
    
    Retorna:
        Sugestão de irrigação com emoji e descrição
    """
    moisture = row['soil_moisture_%']
    rainfall = row['rainfall_mm']
    humidity = row['humidity_%']
    temperature = row['temperature_C']
    
    # Lógica multi-fator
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


def estimate_nutrients(row: dict) -> Dict:
    """
    Estima níveis de P (Fósforo) e K (Potássio) com indicadores indiretos
    
    Indicadores:
    - pH do solo (40%) - disponibilidade química
    - NDVI (30%) - saúde da planta
    - Fertilizante (20%) - fonte de P e K
    - Produtividade (10%) - resultado final
    
    Args:
        row: Dicionário com dados da fazenda
    
    Retorna:
        Dict com P_level, P_icon, P_score, K_level, K_icon, K_score
    """
    ph = row['soil_pH']
    ndvi = row['NDVI_index']
    fertilizer = row['fertilizer_type']
    yield_value = row['yield_kg_per_hectare']
    
    # Score pH (ideal: 6.0-7.0)
    if ph < 5.5:
        ph_score = 1
    elif 5.5 <= ph <= 7.0:
        ph_score = 3
    elif 7.0 < ph <= 7.5:
        ph_score = 2
    else:
        ph_score = 1
    
    # Score NDVI
    if ndvi < 0.4:
        ndvi_score = 1
    elif 0.4 <= ndvi < 0.6:
        ndvi_score = 2
    else:
        ndvi_score = 3
    
    # Score fertilizante
    fert_score = {
        'Inorganic': 3,
        'Mixed': 2,
        'Organic': 1
    }.get(str(fertilizer), 2)
    
    # Score produtividade
    avg_yield = 4000
    if yield_value < avg_yield * 0.7:
        yield_score = 1
    elif yield_value < avg_yield * 1.2:
        yield_score = 2
    else:
        yield_score = 3
    
    # Scores finais com pesos
    p_score = (ph_score * 0.4 + ndvi_score * 0.3 + fert_score * 0.2 + yield_score * 0.1)
    k_score = (ph_score * 0.4 + ndvi_score * 0.25 + fert_score * 0.25 + yield_score * 0.1)
    
    def classify(score: float) -> Tuple[str, str]:
        """Classifica nível de nutriente"""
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


def get_irrigation_status_color(irrigation_type: str) -> str:
    """
    Retorna cor para tipo de irrigação
    
    Args:
        irrigation_type: Tipo de irrigação
    
    Retorna:
        Cor em formato hex
    """
    colors = {
        'Drip': '#1f77b4',
        'Sprinkler': '#ff7f0e',
        'Flood': '#2ca02c',
        'Drip, Sprinkler': '#d62728',
        'None': '#7f7f7f',
    }
    return colors.get(str(irrigation_type), '#808080')


def format_metric(value: float, decimals: int = 1, unit: str = "") -> str:
    """
    Formata valor métrico com unidade
    
    Args:
        value: Valor a formatar
        decimals: Número de casas decimais
        unit: Unidade a exibir
    
    Retorna:
        String formatada
    """
    if value is None:
        return "N/A"
    return f"{value:.{decimals}f}{unit}"
