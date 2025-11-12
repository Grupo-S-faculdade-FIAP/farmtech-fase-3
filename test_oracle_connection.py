#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script para testar a conexão Oracle e validar carregamento de dados
"""

from db_connection import get_sensor_data
import pandas as pd

def test_oracle_connection():
    """Testa conexão direto com o banco Oracle"""
    print("\n" + "="*60)
    print("🔧 TESTE DE CONEXÃO ORACLE")
    print("="*60 + "\n")
    
    print("📍 Tentando carregar dados do Oracle...")
    df = get_sensor_data(use_database=True)
    
    if df is not None and not df.empty:
        print(f"\n✅ SUCESSO! Dados carregados do Oracle")
        print(f"   📊 Total de registros: {len(df)}")
        print(f"   📋 Total de colunas: {len(df.columns)}")
        print(f"\n📋 Colunas disponíveis:")
        for i, col in enumerate(df.columns, 1):
            print(f"   {i:2d}. {col}")
        
        print(f"\n📊 Primeiros 3 registros:")
        print(df.head(3).to_string())
        
        print(f"\n📈 Estatísticas básicas:")
        print(df.describe().to_string())
        
        return True
    else:
        print("\n❌ ERRO! Não foi possível carregar dados do Oracle")
        return False

def test_csv_fallback():
    """Testa fallback para CSV"""
    print("\n" + "="*60)
    print("🔧 TESTE DE FALLBACK CSV")
    print("="*60 + "\n")
    
    print("📍 Tentando carregar dados do CSV...")
    df = get_sensor_data(use_database=False)
    
    if df is not None and not df.empty:
        print(f"\n✅ SUCESSO! Dados carregados do CSV")
        print(f"   📊 Total de registros: {len(df)}")
        print(f"   📋 Total de colunas: {len(df.columns)}")
        return True
    else:
        print("\n❌ ERRO! Não foi possível carregar dados do CSV")
        return False

if __name__ == "__main__":
    print("\n🌾 TESTE DE CONEXÃO - DASHBOARD AGRÍCOLA\n")
    
    # Teste Oracle
    oracle_ok = test_oracle_connection()
    
    # Teste CSV
    csv_ok = test_csv_fallback()
    
    # Resumo
    print("\n" + "="*60)
    print("📋 RESUMO DOS TESTES")
    print("="*60)
    print(f"Oracle Database: {'✅ OK' if oracle_ok else '❌ FALHA'}")
    print(f"CSV Fallback:    {'✅ OK' if csv_ok else '❌ FALHA'}")
    print("="*60 + "\n")
    
    if oracle_ok and csv_ok:
        print("✅ Todos os testes passaram! Dashboard pronto para usar.")
    else:
        print("⚠️  Alguns testes falharam. Verifique a configuração.")
