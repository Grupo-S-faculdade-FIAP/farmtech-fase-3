"""
Módulo de análise de dados agrícolas

Fornece funções para:
- Estimação de nutrientes (P e K)
- Cálculo de sugestões de irrigação
- Análises estatísticas
- Processamento de dados de sensores
"""

from config.settings import NUTRIENT_WEIGHTS, IRRIGATION_THRESHOLDS


def calculate_irrigation_suggestion(row: dict) -> str:
    """
    Calcula sugestões de irrigação baseadas em múltiplos fatores
    
    Args:
        row: Dicionário ou Series com dados da fazenda
    
    Retorna:
        str: Sugestão de irrigação com emoji e descrição
    """
    moisture = row['soil_moisture_%']
    rainfall = row['rainfall_mm']
    humidity = row['humidity_%']
    temperature = row['temperature_C']
    
    moisture_critical = IRRIGATION_THRESHOLDS["soil_moisture_critical"]
    moisture_low = IRRIGATION_THRESHOLDS["soil_moisture_low"]
    moisture_optimal = IRRIGATION_THRESHOLDS["soil_moisture_optimal"]
    rainfall_threshold = IRRIGATION_THRESHOLDS["rainfall_threshold"]
    temp_high = IRRIGATION_THRESHOLDS["temperature_high"]
    humidity_low = IRRIGATION_THRESHOLDS["humidity_low"]
    
    # Lógica de sugestão multi-fator
    if moisture < moisture_critical:
        if rainfall < rainfall_threshold:
            return "🔴 Irrigação URGENTE - Solo muito seco e baixa chuva"
        else:
            return "🟡 Irrigação MODERADA - Aguardar chuva recente"
    elif moisture < moisture_low:
        if temperature > temp_high and humidity < humidity_low:
            return "🟡 Irrigação RECOMENDADA - Clima quente e seco"
        elif rainfall < rainfall_threshold * 2:
            return "🟡 Irrigação MODERADA - Umidade baixa"
        else:
            return "🟢 Irrigação OPCIONAL - Monitorar"
    elif moisture < moisture_optimal:
        if temperature > temp_high + 2 and rainfall < rainfall_threshold:
            return "🟡 Irrigação PREVENTIVA - Condições de evaporação alta"
        else:
            return "🟢 NÃO NECESSÁRIA - Solo adequado"
    else:
        return "🟢 NÃO NECESSÁRIA - Solo bem irrigado"


def estimate_nutrients(row: dict) -> dict:
    """
    Estima níveis de P (Fósforo) e K (Potássio) usando indicadores indiretos
    
    Indicadores utilizados:
    - pH do solo (peso: 40%) - indica disponibilidade química
    - NDVI (peso: 30%) - saúde da planta reflete nutrição
    - Tipo de fertilizante (peso: 20%) - fonte de P e K
    - Produtividade (peso: 10%) - resultado final da nutrição
    
    Args:
        row: Dicionário ou Series com dados da fazenda
    
    Retorna:
        dict: Contém P_level, P_icon, P_score, K_level, K_icon, K_score
    """
    ph = row['soil_pH']
    ndvi = row['NDVI_index']
    fertilizer = row['fertilizer_type']
    yield_value = row['yield_kg_per_hectare']
    
    # Score base do pH (pH ideal para maioria das culturas: 6.0-7.0)
    if ph < 5.5:
        ph_score = 1  # Ácido - baixa disponibilidade
    elif 5.5 <= ph <= 7.0:
        ph_score = 3  # Ideal - boa disponibilidade
    elif 7.0 < ph <= 7.5:
        ph_score = 2  # Levemente alcalino - moderado
    else:
        ph_score = 1  # Muito alcalino - baixa disponibilidade
    
    # Score do NDVI (índice de vegetação normalizado)
    if ndvi < 0.4:
        ndvi_score = 1  # Baixa vegetação - deficiência potencial
    elif 0.4 <= ndvi < 0.6:
        ndvi_score = 2  # Moderada
    else:
        ndvi_score = 3  # Alta - boa nutrição
    
    # Score do tipo de fertilizante
    fert_score = {
        'Inorganic': 3,  # Químico - alto biodisponível P e K
        'Mixed': 2,      # Misto - moderado
        'Organic': 1     # Orgânico - liberação lenta
    }.get(str(fertilizer), 2)
    
    # Score baseado em produtividade (indicador indireto)
    avg_yield = 4000  # Média aproximada em kg/ha
    if yield_value < avg_yield * 0.7:
        yield_score = 1  # Baixa produtividade
    elif yield_value < avg_yield * 1.2:
        yield_score = 2  # Produtividade média
    else:
        yield_score = 3  # Alta produtividade
    
    # Calcular scores finais com pesos
    ph_weight = NUTRIENT_WEIGHTS["ph_weight"]
    ndvi_weight = NUTRIENT_WEIGHTS["ndvi_weight"]
    fert_weight = NUTRIENT_WEIGHTS["fertilizer_weight"]
    yield_weight = NUTRIENT_WEIGHTS["yield_weight"]
    
    p_score = (ph_score * ph_weight + 
               ndvi_score * ndvi_weight + 
               fert_score * fert_weight + 
               yield_score * yield_weight)
    
    k_score = (ph_score * ph_weight + 
               ndvi_score * (ndvi_weight - 0.05) + 
               fert_score * (fert_weight + 0.05) + 
               yield_score * yield_weight)
    
    # Classificar P e K
    def classify_nutrient(score: float) -> tuple:
        """Classifica nível de nutriente baseado no score"""
        if score < 1.7:
            return 'Baixo', '🔴'
        elif score < 2.3:
            return 'Médio', '🟡'
        else:
            return 'Alto', '🟢'
    
    p_level, p_icon = classify_nutrient(p_score)
    k_level, k_icon = classify_nutrient(k_score)
    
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
    Retorna cor para código de cores de tipos de irrigação
    
    Args:
        irrigation_type: Tipo de irrigação (Drip, Sprinkler, etc.)
    
    Retorna:
        str: Cor em formato RGB ou nome
    """
    color_map = {
        'Drip': '#1f77b4',
        'Sprinkler': '#ff7f0e',
        'Flood': '#2ca02c',
        'Drip, Sprinkler': '#d62728',
        'None': '#7f7f7f',
    }
    return color_map.get(str(irrigation_type), '#808080')
