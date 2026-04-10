"""StockAI Brasil — Dashboard interativo de análise de ações da B3 com IA."""

from __future__ import annotations

import streamlit as st
import pandas as pd

from src.data import download_data, get_ticker_info, get_valid_tickers
from src.indicators import add_all_indicators
from src.visuals import (
    plot_candlestick,
    plot_volume,
    plot_sma,
    plot_rsi,
    plot_macd,
    plot_bollinger_bands,
)
from src.ml import (
    prepare_ml_data,
    train_linear_regression,
    predict_future_days,
    calculate_model_accuracy,
    plot_prediction,
)
from src.insights import generate_full_report

# ──────────────────────────────────────────────
# Configuração da página
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="StockAI Brasil",
    page_icon="📈",
    layout="wide",
)

st.title("📈 StockAI Brasil")
st.subheader("Análise de ações da B3 com previsões de Machine Learning")

# ──────────────────────────────────────────────
# Sidebar e controles
# ──────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Configurações")
    ticker = st.selectbox(
        "Escolha o ativo",
        get_valid_tickers(),
        index=0,
    )
    periodo = st.selectbox(
        "Período",
        ["1mo", "3mo", "6mo", "1y", "2y", "5y"],
        index=3,
    )

# ──────────────────────────────────────────────
# Download de dados
# ──────────────────────────────────────────────
with st.spinner(f"Baixando dados de {ticker}..."):
    df = download_data(ticker, period=periodo)

if df is None or df.empty:
    st.error(f"Não foi possível baixar os dados para **{ticker}**. Tente outro ativo ou período.")
    st.stop()

# ──────────────────────────────────────────────
# Informações em tempo real
# ──────────────────────────────────────────────
with st.spinner("Obtendo informações do ativo..."):
    info = get_ticker_info(ticker)

col1, col2, col3, col4 = st.columns(4)
with col1:
    preco = info.get("price")
    st.metric(
        label="Preço atual",
        value=f"R$ {preco:.2f}" if preco else "N/A",
    )
with col2:
    change = info.get("change_percent", 0.0)
    st.metric(
        label="Variação",
        value=f"{change:.2f}%" if change else "N/A",
    )
with col3:
    vol = info.get("volume")
    st.metric(
        label="Volume",
        value=f"{vol:,.0f}" if vol else "N/A",
    )
with col4:
    st.metric(
        label="Setor",
        value=info.get("sector", "N/A"),
    )

st.caption(f"**{info.get('long_name', ticker)}**")

# ──────────────────────────────────────────────
# Indicadores técnicos
# ──────────────────────────────────────────────
df = add_all_indicators(df)

# Métricas de indicadores
col_a, col_b, col_c = st.columns(3)
with col_a:
    st.metric("SMA 20", f"R$ {df['SMA20'].iloc[-1]:.2f}")
with col_b:
    st.metric("SMA 50", f"R$ {df['SMA50'].iloc[-1]:.2f}")
with col_c:
    tendencia = "🟢 Alta" if df["SMA20"].iloc[-1] > df["SMA50"].iloc[-1] else "🔴 Baixa"
    st.metric("Tendência", tendencia)

# ──────────────────────────────────────────────
# Seção 1 — Gráfico de Preço
# ──────────────────────────────────────────────
st.markdown("---")
st.subheader("📊 Gráfico de Preço")
st.plotly_chart(plot_candlestick(df, ticker), use_container_width=True)
st.plotly_chart(plot_volume(df), use_container_width=True)

# ──────────────────────────────────────────────
# Seção 2 — Indicadores Técnicos (abas)
# ──────────────────────────────────────────────
st.markdown("---")
st.subheader("📈 Indicadores Técnicos")

tab_sma, tab_rsi, tab_macd, tab_bb = st.tabs(
    ["Médias Móveis", "RSI", "MACD", "Bollinger"]
)

with tab_sma:
    st.plotly_chart(plot_sma(df), use_container_width=True)

with tab_rsi:
    st.plotly_chart(plot_rsi(df), use_container_width=True)

with tab_macd:
    st.plotly_chart(plot_macd(df), use_container_width=True)

with tab_bb:
    st.plotly_chart(plot_bollinger_bands(df), use_container_width=True)

# ──────────────────────────────────────────────
# Seção 3 — Previsão IA
# ──────────────────────────────────────────────
st.markdown("---")
st.subheader("🔮 Previsão de preço (próximos 30 dias)")

if len(df) > 30:
    X, y, df_ml = prepare_ml_data(df)
    model = train_linear_regression(X, y)
    pred_df = predict_future_days(model, df_ml, days=30)
    r2 = calculate_model_accuracy(model, X, y)

    st.metric("R² Score do modelo", f"{r2:.4f}")
    st.plotly_chart(plot_prediction(df_ml, pred_df), use_container_width=True)

    st.success(
        f"Previsão para daqui a 30 dias: **R$ {pred_df['Previsão'].iloc[-1]:.2f}**"
    )
    st.caption(
        "⚠️ Isso é uma demonstração educacional. Mercado é imprevisível!"
    )
else:
    st.warning(
        "Dados insuficientes para previsão (mínimo de 30 dias necessários)."
    )

# ──────────────────────────────────────────────
# Seção 4 — Insights da IA
# ──────────────────────────────────────────────
st.markdown("---")
st.subheader("💡 Insights gerados pela IA")

report = generate_full_report(df)

st.info(report["momentum"])
st.markdown(f"**Tendência:** {report['tendencia']}")
st.markdown(f"**RSI:** {report['rsi']}")
st.markdown(f"**MACD:** {report['macd']}")
st.markdown(f"**Bollinger:** {report['bollinger']}")

# Recomendação consolidada
bullish_signals = 0
if df["SMA20"].iloc[-1] > df["SMA50"].iloc[-1]:
    bullish_signals += 1
if df["Close"].iloc[-1] > df["SMA20"].iloc[-1]:
    bullish_signals += 1
if 30 <= report["rsi_value"] <= 70:
    bullish_signals += 1
if report["macd_value"] > report["signal_value"]:
    bullish_signals += 1

st.markdown("---")
if bullish_signals >= 3:
    st.success(
        f"📊 **Recomendação geral: {bullish_signals}/4 indicadores bullish** "
        f"→ Visão **positiva** para o ativo no curto prazo."
    )
elif bullish_signals <= 1:
    st.warning(
        f"📊 **Recomendação geral: {bullish_signals}/4 indicadores bullish** "
        f"→ Visão **cautelosa** para o ativo no curto prazo."
    )
else:
    st.info(
        f"📊 **Recomendação geral: {bullish_signals}/4 indicadores bullish** "
        f"→ Mercado **indefinido**. Aguarde mais sinais."
    )

# ──────────────────────────────────────────────
# Rodapé
# ──────────────────────────────────────────────
st.markdown("---")
st.caption(
    "Projeto feito com ❤️ usando Python + Streamlit + IA | StockAI Brasil © 2026"
)
st.caption(
    "⚠️ Este dashboard é educacional e **não** constitui recomendação de investimento."
)
