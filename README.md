# 📈 StockAI Brasil

[![Python](https://img.shields.io/badge/Python-3.12%2B-blue.svg)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.56-FF4B4B.svg)](https://streamlit.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/Tests-70%2B%20passing-brightgreen.svg)](tests/)

> Dashboard interativo de análise de ações da B3 com previsões de Machine Learning.

---

## ✨ Funcionalidades

- 📊 **Gráfico Candlestick** em tempo real com volume negociado
- 📈 **Indicadores Técnicos**: SMA, EMA, RSI, MACD, Bandas de Bollinger
- 🔮 **Previsão de Preço** com Regressão Linear (próximos 30 dias)
- 💡 **Insights Automatizados**: análise de tendência, momentum, sobrecompra/sobrevenda
- 📋 **Recomendação Consolidada**: avaliação multi-indicador (bullish/bearish)
- 🇧🇷 **100% focado no mercado brasileiro**: PETR4, VALE3, ITUB4, BBAS3 e mais

## 🛠️ Tech Stack

| Camada | Tecnologia |
|--------|-----------|
| **Frontend** | Streamlit + Plotly |
| **Dados** | yfinance (Yahoo Finance API) |
| **ML** | scikit-learn (Regressão Linear) |
| **Processamento** | pandas + numpy |
| **Testes** | pytest |
| **Qualidade** | black + flake8 |

## 📁 Estrutura do Projeto

```
stockai-brasil/
├── app.py                    # Entry point do dashboard
├── requirements.txt          # Dependências Python
├── src/
│   ├── data.py               # Coleta e processamento de dados
│   ├── indicators.py         # Indicadores técnicos (SMA, RSI, MACD, etc.)
│   ├── ml.py                 # Modelos de Machine Learning
│   ├── visuals.py            # Gráficos Plotly
│   └── insights.py           # Geração de insights automatizados
├── tests/
│   ├── test_data.py          # Testes do módulo de dados
│   ├── test_indicators.py    # Testes de indicadores
│   ├── test_ml.py            # Testes de ML
│   ├── test_visuals.py       # Testes de visualizações
│   ├── test_insights.py      # Testes de insights
│   └── test_integration.py   # Testes de integração
├── .streamlit/config.toml    # Configurações do Streamlit
└── .gitignore
```

## 🚀 Como Rodar Localmente

### Pré-requisitos

- Python 3.12+
- Git

### Passo a Passo

```bash
# 1. Clone o repositório
git clone https://github.com/cauaprjct/stockai-brasil.git
cd stockai-brasil

# 2. Crie o ambiente virtual
python -m venv .venv

# 3. Ative o ambiente virtual
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 4. Instale as dependências
pip install -r requirements.txt

# 5. Rode o dashboard
streamlit run app.py
```

O dashboard abrirá automaticamente no seu navegador em `http://localhost:8501`.

## 📸 Screenshots

### Dashboard Principal
![Dashboard](screenshots/dashboard-principal.png)

### Gráfico Candlestick
![Candlestick](screenshots/grafico-candlestick.png)

### Indicadores Técnicos
![Indicadores](screenshots/indicadores-tecnicos.png)

### Previsão IA
![Previsão](screenshots/previsao-ia.png)

## 🧪 Testes

```bash
# Rodar todos os testes
pytest tests/ -v

# Rodar com cobertura (opcional)
pytest tests/ -v --cov=src --cov-report=term-missing
```

## 📝 Licença

Distribuído sob a licença MIT. Veja [`LICENSE`](LICENSE) para mais informações.

## 🤝 Contribuindo

Contribuições são bem-vindas! Veja [`CONTRIBUTING.md`](CONTRIBUTING.md) para guidelines.

1. Fork o projeto
2. Crie sua branch (`git checkout -b feature/minha-feature`)
3. Commit suas mudanças (`git commit -m 'feat: adiciona minha feature'`)
4. Push para a branch (`git push origin feature/minha-feature`)
5. Abra um Pull Request

## ⚠️ Disclaimer

Este projeto é **estritamente educacional** e **não constitui recomendação de investimento**. O mercado financeiro é imprevisível e decisões de investimento devem ser baseadas em análise própria ou orientação de profissionais qualificados.

## 📬 Contato

Feito com ❤️ usando Python + Streamlit + IA | StockAI Brasil © 2026

---

[![GitHub](https://img.shields.io/badge/GitHub-Reposit%C3%B3rio-black?style=for-the-badge&logo=github)](https://github.com/cauaprjct/stockai-brasil)
