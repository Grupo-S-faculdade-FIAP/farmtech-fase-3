import oracledb
import pandas as pd
import os
from typing import Optional

class OracleConnection:
    """Classe para gerenciar conexão com banco de dados Oracle"""
    
    def __init__(self):
        self.username = "RM567255"
        self.password = "261191"
        self.host = "oracle.fiap.com.br"
        self.port = 1521
        self.sid = "ORCL"
        self.connection = None
        
    def connect(self) -> bool:
        """
        Estabelece conexão com o banco de dados Oracle
        Returns:
            bool: True se conectado com sucesso, False caso contrário
        """
        try:
            # Usar Thin Mode do oracledb (não precisa de Oracle Client)
            try:
                oracledb.init_oracle_client()
            except:
                # Se falhar, tenta sem inicializar (usa Thin Mode diretamente)
                pass
            
            dsn = oracledb.makedsn(self.host, self.port, sid=self.sid)
            self.connection = oracledb.connect(
                user=self.username,
                password=self.password,
                dsn=dsn
            )
            print("✓ Conectado ao Oracle com sucesso!")
            return True
        except oracledb.DatabaseError as error:
            print(f"✗ Erro ao conectar ao Oracle: {error}")
            return False
        except Exception as e:
            print(f"✗ Erro inesperado: {e}")
            return False
    
    def disconnect(self):
        """Encerra conexão com o banco de dados"""
        if self.connection:
            self.connection.close()
            print("✓ Conexão encerrada")
    
    def fetch_sensors_data(self) -> Optional[pd.DataFrame]:
        """
        Busca dados da tabela SENSORES
        Returns:
            pd.DataFrame: DataFrame com os dados dos sensores ou None se houver erro
        """
        try:
            query = "SELECT * FROM SENSORES"
            df = pd.read_sql(query, self.connection)
            # Converter nomes das colunas para lowercase
            df.columns = df.columns.str.lower()
            # Renomear colunas para corresponder ao esperado pelo app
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
            print(f"✗ Erro ao buscar dados: {e}")
            return None
    
    def fetch_latest_readings(self, limit: int = 100) -> Optional[pd.DataFrame]:
        """
        Busca as últimas leituras dos sensores
        Args:
            limit: Número de registros a retornar
        Returns:
            pd.DataFrame: DataFrame com as leituras mais recentes
        """
        try:
            query = f"""
                SELECT * FROM (
                    SELECT * FROM SENSORES 
                    ORDER BY timestamp DESC
                ) WHERE ROWNUM <= {limit}
            """
            df = pd.read_sql(query, self.connection)
            return df
        except Exception as e:
            print(f"✗ Erro ao buscar leituras recentes: {e}")
            return None

def get_data_from_csv(filepath: str = "sensores_fazenda.csv") -> pd.DataFrame:
    """
    Carrega dados do arquivo CSV como fallback
    Args:
        filepath: Caminho para o arquivo CSV
    Returns:
        pd.DataFrame: DataFrame com os dados dos sensores
    """
    try:
        df = pd.read_csv(filepath)
        print(f"✓ Dados carregados do CSV: {len(df)} registros")
        return df
    except Exception as e:
        print(f"✗ Erro ao carregar CSV: {e}")
        return None

def get_sensor_data(use_database: bool = True) -> pd.DataFrame:
    """
    Função principal para obter dados dos sensores
    Args:
        use_database: Se True, tenta conectar ao banco; se False, usa CSV
    Returns:
        pd.DataFrame: DataFrame com os dados dos sensores
    """
    if use_database:
        db = OracleConnection()
        if db.connect():
            data = db.fetch_sensors_data()
            db.disconnect()
            if data is not None and not data.empty:
                print(f"✓ Carregados {len(data)} registros do Oracle")
                return data
            print("⚠ Dados do banco vazios, usando CSV...")
        else:
            print("⚠ Falha na conexão ao Oracle, usando CSV...")
    
    # Fallback para CSV
    return get_data_from_csv()
