"""
Configurações centralizadas do projeto

Este módulo gerencia todas as variáveis de configuração incluindo:
- Conexão ao banco de dados Oracle
- Parâmetros da aplicação Streamlit
- Configurações de logging
- Paths de arquivos
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Carregar variáveis de ambiente do arquivo .env
load_dotenv()

# ============================================================================
# PATHS
# ============================================================================
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"
CONFIG_DIR = PROJECT_ROOT / "config"

# Criar diretórios se não existirem
LOGS_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

# ============================================================================
# ORACLE DATABASE
# ============================================================================
ORACLE_CONFIG = {
    "host": os.getenv("ORACLE_HOST", "oracle.fiap.com.br"),
    "port": int(os.getenv("ORACLE_PORT", "1521")),
    "sid": os.getenv("ORACLE_SID", "ORCL"),
    "username": os.getenv("ORACLE_USERNAME", "RM567255"),
    "password": os.getenv("ORACLE_PASSWORD", "261191"),
}

# Validar credenciais obrigatórias
if not all([ORACLE_CONFIG["username"], ORACLE_CONFIG["password"]]):
    raise ValueError("Credenciais Oracle não configuradas. Defina ORACLE_USERNAME e ORACLE_PASSWORD")

# ============================================================================
# STREAMLIT
# ============================================================================
STREAMLIT_CONFIG = {
    "page_title": "Dashboard - Sensores Fazenda",
    "page_icon": "🌾",
    "layout": "wide",
    "initial_sidebar_state": "expanded",
}

# Cache TTL em segundos
CACHE_TTL = int(os.getenv("CACHE_TTL", "300"))  # 5 minutos

# ============================================================================
# LOGGING
# ============================================================================
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = LOGS_DIR / "app.log"

LOGGING_CONFIG = {
    "level": LOG_LEVEL,
    "file": str(LOG_FILE),
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "date_format": "%Y-%m-%d %H:%M:%S",
}

# ============================================================================
# DATA FILES
# ============================================================================
CSV_FILE = DATA_DIR / "sensores_fazenda.csv"
if not CSV_FILE.exists():
    CSV_FILE = PROJECT_ROOT / "sensores_fazenda.csv"

# ============================================================================
# FEATURES
# ============================================================================
FEATURES = {
    "use_oracle_by_default": True,
    "enable_analytics": True,
    "enable_export": False,
    "enable_scheduling": False,
}

# ============================================================================
# NUTRIENT ESTIMATION WEIGHTS
# ============================================================================
NUTRIENT_WEIGHTS = {
    "ph_weight": 0.40,
    "ndvi_weight": 0.30,
    "fertilizer_weight": 0.20,
    "yield_weight": 0.10,
}

# ============================================================================
# THRESHOLDS
# ============================================================================
IRRIGATION_THRESHOLDS = {
    "soil_moisture_critical": 20,  # %
    "soil_moisture_low": 30,  # %
    "soil_moisture_optimal": 40,  # %
    "rainfall_threshold": 50,  # mm
    "temperature_high": 30,  # °C
    "humidity_low": 50,  # %
}

SOIL_PH_RANGES = {
    "acidic": {"min": 0, "max": 5.5},
    "neutral": {"min": 5.5, "max": 7.5},
    "alkaline": {"min": 7.5, "max": 14},
}

NDVI_RANGES = {
    "poor": {"min": 0, "max": 0.4},
    "fair": {"min": 0.4, "max": 0.6},
    "good": {"min": 0.6, "max": 0.8},
    "excellent": {"min": 0.8, "max": 1.0},
}

# ============================================================================
# ENVIRONMENT
# ============================================================================
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
DEBUG = ENVIRONMENT == "development"

if DEBUG:
    print(f"🔧 Running in {ENVIRONMENT} mode")
    print(f"📁 Project root: {PROJECT_ROOT}")
    print(f"📄 CSV file: {CSV_FILE}")
