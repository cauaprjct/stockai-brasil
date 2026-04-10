# 📈 StockAI Brasil - Plano de Implementação

> Dashboard interativo de análise de ações da B3 com previsões de Machine Learning.
> **Tech Stack:** Python, Streamlit, yfinance, Plotly, scikit-learn, pandas, numpy

---

## Fase 1: Setup e Configuração Inicial

### 1.1. Ambiente de Desenvolvimento
- [ ] Criar diretório raiz `stockai-brasil/`
- [ ] Inicializar repositório Git (`git init`)
- [ ] Criar `.gitignore` para projeto Python (excluir `__pycache__/`, `.venv/`, `.env`, `*.pyc`)
- [ ] Criar ambiente virtual (`python -m venv .venv`)
- [ ] Ativar ambiente virtual (`.venv\Scripts\activate` no Windows / `source .venv/bin/activate` no Linux/Mac)

### 1.2. Dependências
- [ ] Criar `requirements.txt` com todas as bibliotecas:
  ```
  streamlit>=1.30.0
  yfinance>=0.2.31
  pandas>=2.1.0
  plotly>=5.18.0
  scikit-learn>=1.3.0
  numpy>=1.24.0
  ```
- [ ] Instalar dependências (`pip install -r requirements.txt`)
- [ ] Congelar versões para reproducibilidade (`pip freeze > requirements.txt`)

### 1.3. Estrutura de Diretórios
- [ ] Criar estrutura modular:
  ```
  stockai-brasil/
  ├── app.py                 # Entry point do Streamlit
  ├── requirements.txt
  ├── README.md
  ├── .gitignore
  ├── .streamlit/
  │   └── config.toml        # Configurações do Streamlit
  ├── src/
  │   ├── __init__.py
  │   ├── data.py            # Coleta e processamento de dados
  │   ├── indicators.py      # Indicadores técnicos
  │   ├── ml.py              # Modelos de Machine Learning
  │   ├── visuals.py         # Gráficos Plotly
  │   └── insights.py        # Geração de insights automatizados
  └── tests/
      ├── __init__.py
      └── test_data.py
  ```

---

## Fase 2: Coleta e Processamento de Dados

### 2.1. Módulo `src/data.py`
- [ ] Implementar função `download_data(ticker: str, period: str) -> pd.DataFrame`
  - [ ] Usar `yfinance.download()` para baixar dados históricos
  - [ ] Retornar DataFrame com colunas: Date, Open, High, Low, Close, Volume
  - [ ] Tratar erros (ticker inválido, sem dados, timeout)
  - [ ] Resetar index para coluna Date explícita
- [ ] Implementar função `get_ticker_info(ticker: str) -> dict`
  - [ ] Usar `yfinance.Ticker(ticker).info` para dados em tempo real
  - [ ] Retornar dict com: preço atual, variação %, mercado, setor
- [ ] Implementar função `get_valid_tickers() -> list`
  - [ ] Retornar lista pré-definida de tickers brasileiros populares:
    ```python
    ["PETR4.SA", "VALE3.SA", "ITUB4.SA", "BBAS3.SA", "BBDC4.SA",
     "ABEV3.SA", "WEGE3.SA", "RENT3.SA", "SUZB3.SA", "ELET3.SA"]
    ```

### 2.2. Cache e Performance
- [ ] Adicionar decorator `@st.cache_data` nas funções de download
- [ ] Configurar TTL de 1 hora para cache
- [ ] Testar tempo de carregamento (< 3s para 1 ano de dados)

### 2.3. Testes Unitários
- [ ] Criar `tests/test_data.py`
- [ ] Testar `download_data()` com ticker válido
- [ ] Testar `download_data()` com ticker inválido (deve retornar None ou raise exception)
- [ ] Testar `get_valid_tickers()` retorna lista não-vazia

---

## Fase 3: Indicadores Técnicos

### 3.1. Módulo `src/indicators.py`
- [ ] Implementar função `calculate_sma(series: pd.Series, window: int) -> pd.Series`
  - [ ] Usar `rolling(window).mean()`
  - [ ] Tratar NaNs iniciais
- [ ] Implementar função `calculate_ema(series: pd.Series, window: int) -> pd.Series`
  - [ ] Usar `ewm(span=window, adjust=False).mean()`
- [ ] Implementar função `calculate_rsi(series: pd.Series, window: int = 14) -> pd.Series`
  - [ ] Implementar Relative Strength Index
  - [ ] Fórmula: 100 - (100 / (1 + RS)), onde RS = avg_gain / avg_loss
- [ ] Implementar função `calculate_macd(series: pd.Series) -> tuple`
  - [ ] Retornar MACD line, Signal line, Histogram
  - [ ] EMA 12, EMA 26, Signal EMA 9
- [ ] Implementar função `calculate_bollinger_bands(series: pd.Series, window: int = 20, num_std: float = 2.0) -> tuple`
  - [ ] Retornar upper_band, middle_band, lower_band

### 3.2. Função Agregadora
- [ ] Implementar `add_all_indicators(df: pd.DataFrame) -> pd.DataFrame`
  - [ ] Adicionar SMA20, SMA50 ao DataFrame
  - [ ] Adicionar RSI14
  - [ ] Adicionar MACD (line, signal, histogram)
  - [ ] Adicionar Bollinger Bands (upper, middle, lower)
  - [ ] Retornar DataFrame enriquecido

---

## Fase 4: Visualizações e Gráficos

### 4.1. Módulo `src/visuals.py`
- [ ] Implementar `plot_candlestick(df: pd.DataFrame, ticker: str) -> go.Figure`
  - [ ] Criar gráfico Candlestick com `plotly.graph_objects`
  - [ ] Adicionar traço de preço (Open, High, Low, Close)
  - [ ] Configurar título: "{ticker} - Gráfico de Preço"
  - [ ] Eixos: Data (x), Preço R$ (y)
  - [ ] Height: 500px
- [ ] Implementar `plot_volume(df: pd.DataFrame) -> go.Figure`
  - [ ] Criar gráfico de barras para Volume
  - [ ] Cor dinâmica (verde para alta, vermelho para baixa)
  - [ ] Shared x-axis com candlestick
- [ ] Implementar `plot_sma(df: pd.DataFrame) -> go.Figure`
  - [ ] Plotar Close, SMA20, SMA50 no mesmo gráfico
  - [ ] Linhas com cores distintas e legenda
- [ ] Implementar `plot_rsi(df: pd.DataFrame) -> go.Figure`
  - [ ] Plotar RSI com linhas de sobrecompra (70) e sobrevenda (30)
  - [ ] Zonas destacadas com `add_hrect`
- [ ] Implementar `plot_macd(df: pd.DataFrame) -> go.Figure`
  - [ ] Plotar MACD line, Signal line, Histogram
  - [ ] Cores: MACD (azul), Signal (laranja), Histogram (barras)
- [ ] Implementar `plot_bollinger_bands(df: pd.DataFrame) -> go.Figure`
  - [ ] Plotar preço + bandas superior/inferior
  - [ ] Preencher área entre bandas com `fillcolor`

### 4.2. Integração com Streamlit
- [ ] Usar `st.plotly_chart(fig, use_container_width=True)` para todos os gráficos
- [ ] Adicionar abas ou seções para cada tipo de gráfico
- [ ] Responsividade: gráficos devem se adaptar ao tamanho da tela

---

## Fase 5: Machine Learning e Previsões

### 5.1. Módulo `src/ml.py`
- [ ] Implementar `prepare_ml_data(df: pd.DataFrame) -> tuple`
  - [ ] Criar coluna `Day` como sequência numérica (0, 1, 2, ...)
  - [ ] X = [[Day]], y = Close
  - [ ] Retornar X, y, df_original
- [ ] Implementar `train_linear_regression(X, y) -> LinearRegression`
  - [ ] Treinar modelo `sklearn.linear_model.LinearRegression()`
  - [ ] Retornar modelo treinado
- [ ] Implementar `predict_future_days(model, df: pd.DataFrame, days: int = 30) -> pd.DataFrame`
  - [ ] Gerar array de dias futuros (último_dia + 1 até último_dia + days)
  - [ ] Fazer previsões com `model.predict()`
  - [ ] Retornar DataFrame com colunas: Data, Previsão
- [ ] Implementar `calculate_model_accuracy(model, X, y) -> float`
  - [ ] Calcular R² score do modelo
  - [ ] Retornar métrica para exibição

### 5.2. Gráfico de Previsão
- [ ] Implementar `plot_prediction(df: pd.DataFrame, pred_df: pd.DataFrame) -> go.Figure`
  - [ ] Traço 1: Histórico (Close real)
  - [ ] Traço 2: Previsão (linha tracejada)
  - [ ] Título: "Previsão com Regressão Linear (próximos 30 dias)"
  - [ ] Destacar separação entre histórico e previsão com linha vertical

### 5.3. Exibição no Dashboard
- [ ] Criar seção "🔮 Previsão de preço"
- [ ] Exibir gráfico de previsão
- [ ] Exibir métrica: "Previsão para daqui a 30 dias: R$ {valor}"
- [ ] Exibir R² score do modelo
- [ ] Adicionar disclaimer: "⚠️ Demonstração educacional. Mercado é imprevisível!"

---

## Fase 6: Dashboard Streamlit - UI Principal

### 6.1. Configuração da Página
- [ ] Criar `app.py` como entry point
- [ ] `st.set_page_config(page_title="StockAI Brasil", page_icon="📈", layout="wide")`
- [ ] Adicionar título principal e subtítulo
- [ ] Configurar `.streamlit/config.toml` com tema customizado (opcional)

### 6.2. Sidebar e Controles
- [ ] Criar sidebar com:
  - [ ] `st.selectbox` para escolher ticker (lista de tickers brasileiros)
  - [ ] `st.selectbox` para período (1mo, 3mo, 6mo, 1y, 2y, 5y)
- [ ] Persistir seleções no state (`st.session_state`)

### 6.3. Layout Principal
- [ ] Usar `st.columns()` para métricas em tempo real:
  - [ ] Preço atual (R$)
  - [ ] Variação (%)
  - [ ] Volume
  - [ ] Setor/Mercado
- [ ] Adicionar `st.metric()` com delta (variação positiva/negativa)
- [ ] Exibir dados do ticker (info do yfinance)

### 6.4. Seções do Dashboard
- [ ] Seção 1: "📊 Gráfico de Preço" (Candlestick + Volume)
- [ ] Seção 2: "📈 Indicadores Técnicos" (SMA, RSI, MACD, Bollinger)
  - [ ] Usar abas (`st.tabs()`) para cada indicador
- [ ] Seção 3: "🔮 Previsão IA" (Previsão 30 dias)
- [ ] Seção 4: "💡 Insights da IA" (Análise automatizada)

### 6.5. Métricas de Indicadores
- [ ] Criar 3 colunas com:
  - [ ] SMA 20 (valor atual)
  - [ ] SMA 50 (valor atual)
  - [ ] Tendência (🟢 Alta se SMA20 > SMA50, 🔴 Baixa caso contrário)

---

## Fase 7: Insights Automatizados e Análise

### 7.1. Módulo `src/insights.py`
- [ ] Implementar `analyze_trend(df: pd.DataFrame) -> str`
  - [ ] Comparar SMA20 vs SMA50
  - [ ] Retornar: "🟢 Alta" ou "🔴 Baixa"
- [ ] Implementar `analyze_momentum(df: pd.DataFrame) -> str`
  - [ ] Comparar preço atual vs SMA20
  - [ ] Retornar insight sobre momentum (alta/baixa)
- [ ] Implementar `analyze_rsi(rsi_value: float) -> str`
  - [ ] RSI > 70: "Sobrecompra - possível correção"
  - [ ] RSI < 30: "Sobrevenda - possível recuperação"
  - [ ] Entre 30-70: "Neutro"
- [ ] Implementar `analyze_macd_signal(macd: float, signal: float) -> str`
  - [ ] MACD > Signal: "Sinal de compra"
  - [ ] MACD < Signal: "Sinal de venda"
- [ ] Implementar `generate_full_report(df: pd.DataFrame) -> dict`
  - [ ] Consolidar todos os insights em dict
  - [ ] Retornar: tendência, momentum, RSI, MACD, recomendação

### 7.2. Exibição no Dashboard
- [ ] Criar seção "💡 Insights gerados pela IA"
- [ ] Usar `st.info()`, `st.warning()`, `st.success()` para cada insight
- [ ] Exibir recomendação geral (baseada em múltiplos indicadores)
- [ ] Adicionar explicação técnica para cada insight

---

## Fase 8: Testes e Qualidade de Código

### 8.1. Testes Unitários
- [ ] Instalar pytest (`pip install pytest`)
- [ ] Criar `tests/test_indicators.py`
  - [ ] Testar SMA com dados conhecidos
  - [ ] Testar RSI (valores entre 0 e 100)
  - [ ] Testar MACD retorna 3 valores
- [ ] Criar `tests/test_ml.py`
  - [ ] Testar treinamento de modelo
  - [ ] Testar previsão retorna número correto de dias
- [ ] Criar `tests/test_insights.py`
  - [ ] Testar análise de tendência
  - [ ] Testar análise de RSI

### 8.2. Testes de Integração
- [ ] Testar fluxo completo: download -> indicadores -> ML -> insights
- [ ] Testar com múltiplos tickers (PETR4, VALE3, ITUB4)
- [ ] Testar com múltiplos períodos (1mo, 1y, 5y)

### 8.3. Linting e Formatação
- [ ] Instalar `flake8` e `black`
- [ ] Rodar `black src/ app.py` para formatar
- [ ] Rodar `flake8 src/ app.py` e corrigir warnings
- [ ] Adicionar pré-commit hook (opcional)

---

## Fase 9: Documentação e README

### 9.1. README.md
- [ ] Criar README profissional com:
  - [ ] Título e badge do projeto
  - [ ] Descrição clara e objetiva
  - [ ] Tech stack utilizada
  - [ ] Funcionalidades (lista com bullets)
  - [ ] Como rodar localmente (passo a passo)
  - [ ] Link para deploy (Streamlit Cloud)
  - [ ] Screenshots do dashboard
  - [ ] Licença (MIT)
  - [ ] Badge do GitHub (estrelas, forks, etc.)

### 9.2. Docstrings e Comentários
- [ ] Adicionar docstrings em todas as funções públicas
  - [ ] Descrição, Args, Returns, Example
- [ ] Adicionar type hints em todas as funções
- [ ] Comentários explicativos em lógica complexa (ML, RSI)

### 9.3. LICENSE e CONTRIBUTING
- [ ] Criar `LICENSE` (MIT License)
- [ ] Criar `CONTRIBUTING.md` com guidelines para contribuições
- [ ] Criar `CODE_OF_CONDUCT.md` (opcional)

---

## Fase 10: Deploy e CI/CD

### 10.1. Streamlit Cloud
- [ ] Criar repositório público no GitHub
- [ ] Subir código (`git add`, `git commit`, `git push`)
- [ ] Criar conta em [share.streamlit.io](https://share.streamlit.io)
- [ ] Conectar repositório ao Streamlit Cloud
- [ ] Configurar:
  - [ ] Main branch: `main`
  - [ ] App file: `app.py`
  - [ ] Requirements: `requirements.txt`
- [ ] Testar deploy e validar funcionamento

### 10.2. GitHub Actions (CI/CD)
- [ ] Criar `.github/workflows/ci.yml`
- [ ] Configurar pipeline:
  - [ ] Trigger: push e pull_request na branch `main`
  - [ ] Jobs:
    - [ ] Lint (flake8 + black --check)
    - [ ] Test (pytest)
    - [ ] Build (instalar dependências)
- [ ] Adicionar badge de status no README

### 10.3. Monitoring e Logs
- [ ] Adicionar logging com `st.write` ou `logging` module
- [ ] Monitorar erros de download de dados
- [ ] Exibir mensagens de erro amigáveis para usuário

---

## Fase 11: Polimento e Publicação no LinkedIn

### 11.1. Melhorias de UX
- [ ] Adicionar loading states (`st.spinner`) durante downloads
- [ ] Adicionar mensagens de erro tratadas (ticker inválido, sem dados)
- [ ] Implementar dark mode toggle
- [ ] Adicionar tooltips explicativos
- [ ] Otimizar performance (cache, lazy loading)

### 11.2. Assets para LinkedIn
- [ ] Capturar screenshots do dashboard (mínimo 3)
  - [ ] Visão geral do dashboard
  - [ ] Gráfico candlestick
  - [ ] Previsão de ML
- [ ] Gravar vídeo curto (30-60s) demonstrando funcionamento
- [ ] Criar GIF animado (opcional)

### 11.3. Post para LinkedIn
- [ ] Escrever post com:
  - [ ] Hook chamativo ("🚀 Acabei de construir...")
  - [ ] Lista de funcionalidades
  - [ ] Tech stack mencionada
  - [ ] Link do app (Streamlit Cloud)
  - [ ] Link do GitHub
  - [ ] Call-to-action ("Quem topa trocar ideia?")
  - [ ] Hashtags: #Python #DataScience #MachineLearning #Finanças #B3 #Streamlit
- [ ] Agendar publicação (melhor horário: Terça-Quinta, 8-10h ou 12-14h)

### 11.4. Follow-up
- [ ] Responder comentários nas primeiras 24h
- [ ] Compartilhar em grupos de Python/Data Science
- [ ] Adicionar projeto à seção "Featured" do perfil
- [ ] Atualizar seção "About" e "Experience" do LinkedIn

---

## Fase 12: Melhorias Futuras (Backlog)

### 12.1. Features Avançadas
- [ ] Adicionar mais modelos de ML (Random Forest, LSTM, XGBoost)
- [ ] Backtesting de estratégias
- [ ] Alertas de preço (email, Telegram)
- [ ] Comparação entre múltiplos ativos
- [ ] Análise de sentimento de notícias (NLP)
- [ ] Integração com APIs de notícias financeiras
- [ ] Exportar dados para CSV/Excel
- [ ] Dashboard mobile-responsive

### 12.2. Infraestrutura
- [ ] Dockerizar aplicação (`Dockerfile` + `docker-compose.yml`)
- [ ] Deploy alternativo (Heroku, Render, Railway)
- [ ] Banco de dados para histórico de previsões
- [ ] API REST com FastAPI (backend separado)
- [ ] Rate limiting e autenticação (se necessário)

### 12.3. Comunidade
- [ ] Criar issues para contributors externos
- [ ] Adicionar template de PR e Issue
- [ ] Documentar arquitetura e decisões técnicas
- [ ] Criar demo interativo no README

---

## 📋 Checklist de Validação Final

Antes de publicar no LinkedIn, valide:

- [ ] App roda localmente sem erros (`streamlit run app.py`)
- [ ] Todos os tickers funcionam (PETR4, VALE3, ITUB4, etc.)
- [ ] Todos os períodos funcionam (1mo a 5y)
- [ ] Gráficos renderizam corretamente
- [ ] Previsão de ML aparece para dados > 30 dias
- [ ] Insights são gerados corretamente
- [ ] Deploy no Streamlit Cloud está funcionando
- [ ] README está completo e profissional
- [ ] Testes passam (`pytest`)
- [ ] Código está formatado (`black`) e sem warnings (`flake8`)
- [ ] Screenshots e vídeo estão prontos
- [ ] Post do LinkedIn está revisado

---

**Status do Projeto:** 🚧 Em Planejamento
**Início Estimado:** [Data]
**Entrega Estimada:** [Data]

---

> ⚠️ **Disclaimer:** Este projeto é educacional e não constitui recomendação de investimento. Mercado financeiro é imprevisível.
