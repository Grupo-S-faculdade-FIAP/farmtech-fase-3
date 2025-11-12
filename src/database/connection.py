"""
Módulo de gerenciamento de conexões com banco de dados Oracle

Este módulo fornece:
- Classe OracleConnection para gerenciar conexões
- Fallback automático para CSV em caso de falha
- Cache de dados com TTL
- Transformação automática de tipos e nomes de colunas
"""

import oracledb
import pandas as pd
from typing import Optional
from pathlib import Path
from config.settings import ORACLE_CONFIG, CSV_FILE, CACHE_TTL
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class OracleConnection:
    """
    Gerencia conexão com banco de dados Oracle
    
    Attributes:
        username (str): Nome de usuário Oracle
        password (str): Senha Oracle
        host (str): Host do servidor
        port (int): Porta do servidor
        sid (str): SID do banco
        connection: Conexão ativa com Oracle
    """
    
    def __init__(self):
        """Inicializa configurações de conexão"""
        self.username = ORACLE_CONFIG["username"]
        self.password = ORACLE_CONFIG["password"]
        self.host = ORACLE_CONFIG["host"]
        self.port = ORACLE_CONFIG["port"]
        self.sid = ORACLE_CONFIG["sid"]
        self.connection = None
    
    def connect(self) -> bool:
        """
        Estabelece conexão com o banco de dados Oracle
        
        Retorna:
            bool: True se conectado com sucesso, False caso contrário
        """
        try:
            try:
                oracledb.init_oracle_client()
            except:
                pass
            
            dsn = oracledb.makedsn(self.host, self.port, sid=self.sid)
            self.connection = oracledb.connect(
                user=self.username,
                password=self.password,
                dsn=dsn
            )
            logger.info(f"✓ Conectado ao Oracle em {self.host}:{self.port}/{self.sid}")
            return True
        except oracledb.DatabaseError as error:
            logger.error(f"✗ Erro de banco de dados: {error}")
            return False
        except Exception as e:
            logger.error(f"✗ Erro inesperado: {e}")
            return False
    
    def disconnect(self):
        """Encerra conexão com o banco de dados"""
        if self.connection:
            self.connection.close()
            logger.info("✓ Conexão encerrada")
    
    def fetch_sensors_data(self) -> Optional[pd.DataFrame]:
        """
        Busca dados da tabela SENSORES com transformação automática
        
        Retorna:
            pd.DataFrame: DataFrame com dados dos sensores ou None se houver erro
        """
        try:
            query = "SELECT * FROM SENSORES"
            df = pd.read_sql(query, self.connection)
            logger.info(f"✓ Consultado SENSORES: {len(df)} registros")
            
            # Converter nomes das colunas para lowercase
            df.columns = df.columns.str.lower()
            
            # Mapeamento de colunas
            column_mapping = {
                'farm_id': 'farm_id',
                'region': 'region',
                'crop_type': 'crop_type',
                'soil_moisture': 'soil_moisture_%',
                'soil_ph': 'soil_pH',
                'temperature_c': 'temperature_C',
                'rainfall_mm': 'rainfall_mm',
                'humidity': 'humidity_%',
                'sunlight_hours': 'sunlight_hours',
                'irrigation_type': 'irrigation_type',
                'fertilizer_type': 'fertilizer_type',
                'pesticide_usage_ml': 'pesticide_usage_ml',
                'sowing_date': 'sowing_date',
                'harvest_date': 'harvest_date',
                'total_days': 'total_days',
                'yield_kg_per_hectare': 'yield_kg_per_hectare',
                'sensor_id': 'sensor_id',
                'timestamp': 'timestamp',
                'latitude': 'latitude',
                'longitude': 'longitude',
                'ndvi_index': 'NDVI_index',
                'crop_disease_status': 'crop_disease_status'
            }
            df.rename(columns=column_mapping, inplace=True)
            
            # Converter tipos de dados
            numeric_cols = ['soil_moisture_%', 'soil_pH', 'temperature_C', 'rainfall_mm', 
                           'humidity_%', 'sunlight_hours', 'pesticide_usage_ml', 'total_days', 
                           'yield_kg_per_hectare', 'NDVI_index', 'latitude', 'longitude']
            for col in numeric_cols:
                if col in df.columns:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
            
            return df
        except Exception as e:
            logger.error(f"✗ Erro ao buscar dados: {e}")
            return None


def get_data_from_csv(filepath: Path = CSV_FILE) -> Optional[pd.DataFrame]:
    """
    Carrega dados do arquivo CSV como fallback
    
    Args:
        filepath: Caminho para o arquivo CSV
    
    Retorna:
        pd.DataFrame: DataFrame com dados dos sensores ou None se houver erro
    """
    try:
        if not filepath.exists():
            logger.warning(f"⚠ Arquivo CSV não encontrado: {filepath}")
            return None
        
        df = pd.read_csv(filepath)
        logger.info(f"✓ CSV carregado: {len(df)} registros de {filepath}")
        return df
    except Exception as e:
        logger.error(f"✗ Erro ao carregar CSV: {e}")
        return None


def get_sensor_data(use_database: bool = True) -> Optional[pd.DataFrame]:
    """
    Função principal para obter dados dos sensores com fallback automático
    
    Args:
        use_database: Se True, tenta conectar ao Oracle; se False, usa CSV
    
    Retorna:
        pd.DataFrame: DataFrame com dados dos sensores
    """
    if use_database:
        db = OracleConnection()
        if db.connect():
            data = db.fetch_sensors_data()
            db.disconnect()
            if data is not None and not data.empty:
                logger.info(f"✓ Carregados {len(data)} registros do Oracle")
                return data
            logger.warning("⚠ Dados do banco vazios, usando CSV...")
        else:
            logger.warning("⚠ Falha na conexão ao Oracle, usando CSV...")
    
    # Fallback para CSV
    data = get_data_from_csv()
    if data is None or data.empty:
        logger.error("✗ Falha ao carregar dados de qualquer fonte")
    return data
