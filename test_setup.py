"""
Script de teste para validar a conexão com o banco de dados Oracle
e verificar a instalação das dependências
"""

import sys

def test_imports():
    """Testa se todas as bibliotecas necessárias estão instaladas"""
    print("=" * 60)
    print("TESTANDO IMPORTAÇÕES DE BIBLIOTECAS")
    print("=" * 60)
    
    libraries = {
        'pandas': 'Manipulação de dados',
        'streamlit': 'Framework do dashboard',
        'plotly': 'Visualizações gráficas',
        'oracledb': 'Conexão com Oracle (Thin Mode)'
    }
    
    failed = []
    
    for lib, description in libraries.items():
        try:
            __import__(lib)
            print(f"✓ {lib:15} - OK ({description})")
        except ImportError as e:
            print(f"✗ {lib:15} - ERRO ({description})")
            failed.append(lib)
    
    print("\n")
    
    if failed:
        print("⚠ BIBLIOTECAS NÃO INSTALADAS:")
        for lib in failed:
            print(f"   - {lib}")
        print("\nPara instalar, execute:")
        print("   pip install -r requirements.txt")
        return False
    else:
        print("✓ Todas as bibliotecas estão instaladas!")
        return True

def test_oracle_client():
    """Testa se a conexão com Oracle funciona"""
    print("=" * 60)
    print("TESTANDO CONEXÃO COM ORACLE (THIN MODE)")
    print("=" * 60)
    
    try:
        import oracledb
        print(f"✓ oracledb versão: {oracledb.__version__}")
        print(f"✓ Modo Thin (sem Oracle Client instalado)")
        return True
    except Exception as e:
        print(f"✗ Erro ao verificar oracledb: {e}")
        return False

def test_csv_file():
    """Testa se o arquivo CSV existe e pode ser lido"""
    print("\n" + "=" * 60)
    print("TESTANDO ARQUIVO CSV")
    print("=" * 60)
    
    try:
        import pandas as pd
        df = pd.read_csv('sensores_fazenda.csv')
        print(f"✓ Arquivo CSV encontrado")
        print(f"✓ Registros: {len(df)}")
        print(f"✓ Colunas: {len(df.columns)}")
        print(f"\nPrimeiras colunas: {', '.join(df.columns[:5].tolist())}")
        return True
    except FileNotFoundError:
        print("✗ Arquivo 'sensores_fazenda.csv' não encontrado")
        return False
    except Exception as e:
        print(f"✗ Erro ao ler CSV: {e}")
        return False

def test_database_connection():
    """Testa conexão com o banco de dados Oracle"""
    print("\n" + "=" * 60)
    print("TESTANDO CONEXÃO COM BANCO DE DADOS ORACLE")
    print("=" * 60)
    
    try:
        from db_connection import OracleConnection
        
        db = OracleConnection()
        print(f"Tentando conectar a {db.host}:{db.port}/{db.sid}...")
        
        if db.connect():
            print("✓ Conexão estabelecida com sucesso!")
            
            # Tentar buscar dados
            data = db.fetch_sensors_data()
            if data is not None and not data.empty:
                print(f"✓ Dados recuperados: {len(data)} registros")
            else:
                print("⚠ Conexão OK, mas sem dados retornados")
            
            db.disconnect()
            return True
        else:
            print("✗ Falha na conexão")
            print("\n⚠ POSSÍVEIS CAUSAS:")
            print("   - Servidor indisponível")
            print("   - Credenciais incorretas")
            print("   - Problemas de rede/firewall")
            return False
            
    except ImportError as e:
        print(f"✗ Erro ao importar módulo: {e}")
        return False
    except Exception as e:
        print(f"✗ Erro inesperado: {e}")
        return False

def main():
    """Executa todos os testes"""
    print("\n" + "🔧" * 30)
    print("TESTE DE CONFIGURAÇÃO DO DASHBOARD")
    print("🔧" * 30 + "\n")
    
    results = {
        'Bibliotecas': test_imports(),
        'Oracle Client': test_oracle_client(),
        'Arquivo CSV': test_csv_file(),
        'Conexão Oracle': test_database_connection()
    }
    
    print("\n" + "=" * 60)
    print("RESUMO DOS TESTES")
    print("=" * 60)
    
    for test_name, result in results.items():
        status = "✓ PASSOU" if result else "✗ FALHOU"
        print(f"{test_name:20} - {status}")
    
    print("\n")
    
    all_passed = all(results.values())
    csv_ok = results['Arquivo CSV']
    
    if all_passed:
        print("🎉 TUDO PRONTO! Execute o dashboard com:")
        print("   streamlit run app.py")
    elif csv_ok and results['Bibliotecas']:
        print("⚠ O dashboard pode funcionar com CSV (sem conexão Oracle)")
        print("   Execute: streamlit run app.py")
        print("   Desmarque 'Conectar ao Banco Oracle' no dashboard")
    else:
        print("❌ Corrija os erros acima antes de executar o dashboard")
        print("\nPara instalar dependências:")
        print("   pip install -r requirements.txt")

if __name__ == "__main__":
    main()
