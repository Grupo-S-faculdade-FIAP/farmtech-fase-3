# 📁 Estrutura do Projeto

## Visão Geral

```
trabalho-fase-3/
├── dashboard.py              # ⭐ Aplicação principal (Streamlit)
├── db_connection.py          # Gerenciador de conexão Oracle
├── helpers.py                # Funções utilitárias
├── analyze_data.py           # Script de análise estatística
├── test_setup.py             # Testes de configuração
│
├── requirements.txt          # Dependências do projeto
├── .env.example              # Exemplo de variáveis de ambiente
├── .gitignore                # Arquivos a ignorar no Git
│
├── README.md                 # Documentação principal
├── ESTRUTURA.md              # Este arquivo
│
├── data/
│   └── sensores_fazenda.csv  # Dataset (500 registros)
│
├── logs/                     # Logs da aplicação
│
└── venv/                     # Virtual environment (não commitado)
```

## 📄 Arquivos Principais

### `dashboard.py`
- **Propósito**: Aplicação Streamlit principal
- **Responsabilidades**:
  - Interface do usuário
  - Visualizações com Plotly
  - Filtros e controles
  - Cache de dados

### `db_connection.py`
- **Propósito**: Gerenciar conexão com Oracle Database
- **Funções principais**:
  - `OracleConnection`: Classe para conectar ao banco
  - `get_sensor_data()`: Função principal com fallback CSV
  - Transformação automática de tipos e nomes de colunas

### `helpers.py`
- **Propósito**: Funções utilitárias reutilizáveis
- **Funções principais**:
  - `calculate_irrigation_suggestion()`: Sugestões de irrigação
  - `estimate_nutrients()`: Estimação de P e K
  - `get_irrigation_status_color()`: Mapeamento de cores
  - `format_metric()`: Formatação de valores

### `analyze_data.py`
- **Propósito**: Análise estatística dos dados
- **Funcionalidades**:
  - Estatísticas descritivas
  - Análise de produtividade
  - Identificação de prioridades
  - Recomendações

### `test_setup.py`
- **Propósito**: Validar configuração inicial
- **Testes**:
  - Verificação de imports
  - Teste de conexão Oracle
  - Validação de arquivo CSV

## 🔧 Configuração

### `.env.example`
Arquivo de exemplo com as variáveis necessárias:
```bash
ORACLE_HOST=oracle.fiap.com.br
ORACLE_PORT=1521
ORACLE_SID=ORCL
ORACLE_USERNAME=RM567255
ORACLE_PASSWORD=261191
```

**Como usar**:
```bash
# Copiar e renomear
cp .env.example .env

# Preencher valores (já preenchidos com defaults)
```

### `requirements.txt`
Dependências organizadas por categoria:
- Framework Web: streamlit
- Data Processing: pandas, numpy
- Visualização: plotly
- Database: oracledb
- Environment: python-dotenv
- Análise: statsmodels, scikit-learn

## 🚀 Como Executar

### Instalação Inicial
```bash
# 1. Criar virtual environment
python -m venv venv

# 2. Ativar venv
venv\Scripts\activate

# 3. Instalar dependências
pip install -r requirements.txt

# 4. Configurar ambiente
cp .env.example .env
```

### Executar Dashboard
```bash
streamlit run dashboard.py
```

Acesso: http://localhost:8501

### Executar Análise
```bash
python analyze_data.py
```

### Testar Configuração
```bash
python test_setup.py
```

## 📊 Fluxo de Dados

```
┌─────────────────────────────────────────────────────┐
│ Usuário acessa: http://localhost:8501              │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│ dashboard.py carrega dados com load_data()          │
└─────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────┐
│ db_connection.get_sensor_data(use_database=True)    │
└─────────────────────────────────────────────────────┘
                        ↓
                ┌───────┴───────┐
                ↓               ↓
        ✓ Oracle        ✗ Fallback CSV
        conectado       (sensores_fazenda.csv)
                ↓               ↓
                └───────┬───────┘
                        ↓
        ┌───────────────────────────────────┐
        │ Transformação de dados:           │
        │ - Nomes de colunas (UPPERCASE)   │
        │ - Tipos numéricos                 │
        └───────────────────────────────────┘
                        ↓
        ┌───────────────────────────────────┐
        │ process_data(): Adiciona          │
        │ - Sugestões de irrigação          │
        │ - Estimação de P e K              │
        └───────────────────────────────────┘
                        ↓
        ┌───────────────────────────────────┐
        │ Dashboard renderiza com Plotly    │
        │ e Streamlit components            │
        └───────────────────────────────────┘
```

## 🎯 Boas Práticas Implementadas

✅ **Separação de Responsabilidades**
- Dashboard: UI
- db_connection: Dados
- helpers: Lógica de negócio

✅ **Caching**
- TTL de 5 minutos
- Reduz consultas ao banco

✅ **Variáveis de Ambiente**
- Credenciais seguras
- Configuração flexível

✅ **Documentação**
- Docstrings em todas as funções
- README detalhado
- Exemplos de uso

✅ **Tratamento de Erros**
- Fallback automático para CSV
- Validação de dados
- Mensagens claras

✅ **Versionamento**
- .gitignore bem configurado
- requirements.txt exato
- Changelog implícito

## 📝 Convenções de Código

### Nomes de Variáveis
- `snake_case` para variáveis e funções
- `UPPER_CASE` para constantes
- Descritivos e em inglês

### Documentação
```python
def exemplo(param: str) -> dict:
    """
    Descrição breve
    
    Args:
        param: Descrição do parâmetro
    
    Retorna:
        Descrição do retorno
    """
```

### Imports
```python
# Ordem: stdlib, third-party, local
import os
from pathlib import Path

import pandas as pd
import streamlit as st

from db_connection import get_sensor_data
```

## 🐛 Troubleshooting

### ModuleNotFoundError: No module named 'oracledb'
```bash
pip install oracledb
```

### Conexão Oracle falha
```bash
python test_setup.py  # Verificar configuração
```

### Arquivo CSV não encontrado
Certificar que `sensores_fazenda.csv` está na raiz do projeto

## 📈 Próximos Passos (Opcional)

- [ ] Adicionar autenticação de usuários
- [ ] Implementar export para Excel/PDF
- [ ] Scheduler para atualização automática
- [ ] Testes unitários (pytest)
- [ ] CI/CD com GitHub Actions
- [ ] Deploy em produção

## 👥 Autores

Projeto FIAP - Dashboard de Sensores Agrícolas

---

**Última atualização**: Novembro 2024
