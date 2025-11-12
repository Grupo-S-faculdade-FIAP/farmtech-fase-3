# 🌾 Dashboard de Monitoramento de Sensores Agrícolas

Dashboard interativo desenvolvido em Python com Streamlit para visualização e análise de dados de sensores em fazendas. Conecta-se ao banco de dados Oracle FIAP com fallback automático para CSV.

## ✨ Características

### 📊 Visualizações Interativas
- **Umidade do Solo**: Histograma de distribuição com indicadores de alerta
- **pH do Solo**: Box plot por tipo de cultura com classificação ácido/neutro/alcalino
- **Temperatura**: Scatter plot correlacionando temperatura vs umidade do ar
- **Estimativa de P e K**: Análise qualitativa baseada em indicadores indiretos (pH, NDVI, fertilizante, produtividade)
- **Saúde das Culturas**: Índice NDVI com visualização por tipo de cultura e status de doença

### 💧 Análise de Irrigação
- Distribuição de tipos de irrigação (Drip, Sprinkler, Manual, None)
- Produtividade média por tipo de sistema
- Sugestões inteligentes baseadas em: umidade, precipitação, temperatura, humidade do ar
- Sistema de alertas: 🔴 Urgente | 🟡 Moderada | 🟢 Opcional

### 🔬 Estimativa de Nutrientes (P e K)
- Análise **qualitativa** baseada em indicadores:
  - pH do solo (principal fator - 40% do peso)
  - NDVI (saúde da planta - 25-30%)
  - Tipo de fertilizante (20-25%)
  - Produtividade (10%)
- Classificação: 🔴 Baixo | 🟡 Médio | 🟢 Alto
- **⚠️ Não substitui análise química laboratorial** - Use como triagem

### 🗄️ Banco de Dados
- **Conexão Oracle**: Automática com credenciais pré-configuradas
- **Fallback CSV**: Se Oracle não estiver disponível, usa `sensores_fazenda.csv`
- **Modo Thin**: Sem necessidade de Oracle Instant Client instalado

## 🚀 Início Rápido

### 1. Instalação de Dependências
```bash
# Na pasta do projeto
pip install -r requirements.txt
```

### 2. Executar o Dashboard
```bash
streamlit run app.py
```

O dashboard abrirá automaticamente em: **http://localhost:8501**

### 3. Executar Análise de Dados
```bash
python analyze_data.py
```

Gera relatório completo com estatísticas dos dados.

## 📁 Estrutura do Projeto

```
trabalho-fase-3/
├── venv/                    # Ambiente virtual Python
├── app.py                   # 🎯 Dashboard principal (Streamlit)
├── db_connection.py         # 🔌 Conexão com Oracle/CSV
├── analyze_data.py          # 📊 Análise exploratória dos dados
├── test_setup.py            # ✅ Testes de instalação/conexão
├── sensores_fazenda.csv     # 📄 Dados de backup (500 registros)
├── requirements.txt         # 📦 Dependências Python
└── README.md                # 📖 Este arquivo
```

## 🔧 Configuração Oracle

As credenciais já estão pré-configuradas em `db_connection.py`:

```python
username = "RM567255"
password = "261191"
host = "oracle.fiap.com.br"
port = 1521
sid = "ORCL"
```

**Como usar:**
- Dashboard marca automaticamente "Conectar ao Banco Oracle"
- Se falhar, usa CSV automaticamente
- Para desabilitar Oracle: desmarque a opção na sidebar

## 📊 Dados Disponíveis

**Tabela:** `SENSORES` (500 registros)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| farm_id | TEXT | ID da fazenda |
| region | TEXT | Região (North India, South USA, etc.) |
| crop_type | TEXT | Tipo de cultura (Wheat, Maize, Rice, Soybean, Cotton) |
| soil_moisture_% | FLOAT | Umidade do solo (%) |
| soil_pH | FLOAT | pH do solo (0-14) |
| temperature_C | FLOAT | Temperatura (°C) |
| rainfall_mm | FLOAT | Precipitação (mm) |
| humidity_% | FLOAT | Umidade do ar (%) |
| sunlight_hours | FLOAT | Horas de sol/dia |
| irrigation_type | TEXT | Tipo de irrigação |
| fertilizer_type | TEXT | Tipo de fertilizante |
| pesticide_usage_ml | FLOAT | Uso de pesticida (ml) |
| yield_kg_per_hectare | FLOAT | Produtividade (kg/ha) |
| NDVI_index | FLOAT | Índice de vegetação (0-1) |
| crop_disease_status | TEXT | Status de doença (None, Mild, Moderate, Severe) |

## 🛠️ Comandos Úteis

### Gerenciar Ambiente
```bash
# Ativar ambiente virtual
venv\Scripts\activate

# Desativar ambiente
deactivate

# Instalar novo pacote
pip install nome_pacote

# Atualizar pacotes
pip install -r requirements.txt --upgrade

# Listar pacotes instalados
pip list
```

### Executar Scripts
```bash
# Dashboard Streamlit
streamlit run app.py

# Análise de dados
python analyze_data.py

# Testar configuração
python test_setup.py
```

## 📈 Funcionalidades Detalhadas

### Aba 1: Umidade do Solo
- Histograma de distribuição
- Indicador de limite ideal (30%)
- Estatísticas: mínimo, máximo, mediana, desvio padrão
- Classificação: Seco (<20%), Moderado (20-40%), Úmido (>40%)

### Aba 2: pH do Solo
- Box plot por tipo de cultura
- Linha de referência para pH neutro (6.5-7.0)
- Contadores de pH por classificação (ácido, neutro, alcalino)

### Aba 3: Temperatura
- Scatter plot: Temperatura vs Umidade do Ar
- Colorido por região
- Tamanho das bolhas proporcional à precipitação

### Aba 4: Nutrientes P & K
- **Distribuição visual** de níveis (pizza charts)
- **Scatter plot** pH vs NDVI (colorido por nível de P)
- **Gráfico** K por tipo de cultura
- **Tabela** de fazendas com deficiência estimada
- **Recomendações** de correção de nutrientes

### Seção: Status de Irrigação
- Distribuição de tipos de irrigação
- Produtividade média por tipo
- Tabela detalhada com filtros

### Seção: Sugestões de Irrigação
- Análise automática por fazenda
- Indicadores visuais (emoji com cores)
- Tabela priorizada por necessidade

### Seção: Análise Avançada
- Correlação entre precipitação e umidade
- NDVI por tipo de cultura e status de doença

## 🎯 Filtros Disponíveis

Na barra lateral (sidebar):
- **Região**: Filtra por região geográfica (Todas, North India, South USA, etc.)
- **Tipo de Cultura**: Filtra por cultura (Todas, Wheat, Maize, etc.)
- **Conectar ao Banco Oracle**: Ativa/desativa conexão com banco

## 🔬 Metodologia de Estimativa P & K

### Por que estimar P e K?
Sensores de pH medem pH, mas não P (Fósforo) e K (Potássio) diretamente. A estimativa é baseada em relações agronômicas comprovadas:

### Fatores Considerados
1. **pH do Solo (40% de peso)**
   - pH 6.0-7.0 = boa disponibilidade
   - pH < 5.5 = baixa disponibilidade (P e K "presos")
   - pH > 7.5 = baixa disponibilidade (precipitação)

2. **NDVI (25-30% de peso)**
   - NDVI > 0.6 = boa nutrição
   - NDVI < 0.4 = possível deficiência

3. **Tipo de Fertilizante (20-25% de peso)**
   - Inorgânico = alto P e K
   - Misto = moderado
   - Orgânico = baixo (liberação lenta)

4. **Produtividade (10% de peso)**
   - Yield alto indica nutrição adequada
   - Yield baixo pode indicar deficiência

### Fórmula
```
P_score = (pH_score × 0.40) + (NDVI_score × 0.30) + 
          (Fertilizer_score × 0.20) + (Yield_score × 0.10)

Classificação:
- Score < 1.7 = Baixo 🔴
- Score 1.7-2.3 = Médio 🟡
- Score > 2.3 = Alto 🟢
```

### Taxa de Acerto
Esperada: **65-75%** para triagem (suficiente para priorizar análises laboratoriais)

### ⚠️ Limitações
- Não substitui análise química de solo
- Use como **indicador preliminar**
- Sempre confirme com laboratório antes de aplicar fertilizantes

## 🆘 Troubleshooting

### Dashboard não inicia
```bash
# Ative o ambiente virtual primeiro
venv\Scripts\activate
streamlit run app.py
```

### Erro de módulo não encontrado
```bash
# Reinstale dependências
pip install -r requirements.txt
```

### Oracle não conecta
- Dashboard usa CSV automaticamente como fallback
- Verifique se `sensores_fazenda.csv` existe
- Credenciais pré-configuradas em `db_connection.py`

### Porta 8501 já em uso
```bash
# Execute em porta diferente
streamlit run app.py --server.port 8502
```

## 📊 Exemplo de Saída

**Análise de Dados:**
```
ANÁLISE EXPLORATÓRIA DOS DADOS DE SENSORES
Total de registros: 500
Total de colunas: 22

Umidade do solo: média 26.75% (min 10.16%, máx 44.98%)
pH do solo: média 6.52 (min 5.51, máx 7.50)
Temperatura: média 24.68°C
Produtividade: média 4032.93 kg/ha
```

## 📦 Dependências

| Pacote | Versão | Função |
|--------|--------|--------|
| streamlit | ≥1.35.0 | Framework do dashboard |
| pandas | ≥2.1.0 | Manipulação de dados |
| plotly | ≥5.18.0 | Gráficos interativos |
| oracledb | ≥3.0.0 | Conexão Oracle (Thin Mode) |
| python-dotenv | ≥1.0.0 | Variáveis de ambiente |
| numpy | ≥1.23.0 | Computações numéricas |

## 🔐 Segurança

**Credenciais Oracle:**
```
Usuário: RM567255
Senha: 261191
Host: oracle.fiap.com.br:1521
SID: ORCL
```

⚠️ Em produção, use variáveis de ambiente ou `.env` (veja `.env.example`)

## 📝 Estrutura de Código

### `app.py` (Dashboard)
- `estimate_nutrients()` - Calcula scores de P e K
- `calculate_irrigation_suggestion()` - Gera sugestões de irrigação
- Seções: Métricas | Parâmetros Solo | Irrigação | Análise Avançada

### `db_connection.py` (Banco de Dados)
- `OracleConnection` - Classe de conexão
- `get_sensor_data()` - Carrega dados
- Fallback automático para CSV

### `analyze_data.py` (Análise)
- Estatísticas descritivas
- Correlações entre variáveis
- Recomendações agronômicas

### `test_setup.py` (Testes)
- Verifica importações de bibliotecas
- Testa conexão Oracle
- Valida arquivo CSV

## 🎓 Créditos

- **Projeto**: FIAP - Fase 3
- **Tecnologias**: Python, Streamlit, Pandas, Plotly, Oracle Database
- **Data**: Novembro 2025
- **Autor**: Desenvolvido para análise agrícola

## 📞 Suporte

Para problemas:
1. Execute `python test_setup.py` para diagnóstico
2. Verifique `requirements.txt` e reinstale se necessário
3. Consulte documentação do Streamlit: https://docs.streamlit.io
4. Documentação oracledb: https://python-oracledb.readthedocs.io

---

**🚀 Pronto para usar! Execute `streamlit run app.py` para começar.**
