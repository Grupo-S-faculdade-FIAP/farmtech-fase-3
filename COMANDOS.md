# 📝 Comandos Úteis

## Setup Inicial

```bash
# Criar virtual environment
python -m venv venv

# Ativar (Windows)
venv\Scripts\activate

# Ativar (Linux/Mac)
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt

# Copiar configuração
cp .env.example .env
```

## Executar Projeto

```bash
# Dashboard principal
streamlit run dashboard.py

# Análise estatística
python analyze_data.py

# Testar configuração
python test_setup.py

# Limpar cache Streamlit
streamlit cache clear
```

## Desenvolvimento

```bash
# Listar pacotes instalados
pip list

# Atualizar pacote
pip install --upgrade streamlit

# Salvar atualizações
pip freeze > requirements.txt

# Desativar venv
deactivate
```

## Troubleshooting

```bash
# Ver versão Python
python --version

# Verificar importes
python -c "import streamlit; print(streamlit.__version__)"

# Ver erros Oracle
python test_setup.py

# Ver logs
type logs\app.log

# Buscar erro específico
findstr "ERROR" logs\app.log
```

## Git

```bash
# Preparar commit
git status
git add .
git commit -m "feat: descrição"

# Enviar
git push origin master

# Ver histórico
git log --oneline
```

## Verificações

```bash
# Sintaxe Python
python -m py_compile dashboard.py

# Listar arquivos
dir
ls -la

# Contar linhas
find . -name "*.py" -exec wc -l {} +
```

## Limpeza

```bash
# Remover cache Python
rmdir /s /q __pycache__
find . -type d -name "__pycache__" -exec rm -r {} +

# Remover arquivos temporários
del *.tmp
find . -name "*.pyc" -delete

# Reset venv
rmdir /s venv
python -m venv venv
```

---

**Tip**: Sempre ativar venv antes de trabalhar no projeto! 🎯
