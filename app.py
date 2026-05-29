"""StockAI Brasil — Dashboard interativo de análise de ações da B3 com IA."""

from __future__ import annotations

import pandas as pd
import streamlit as st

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
    st.error(
        f"Não foi possível baixar os dados para **{ticker}**. Tente outro ativo ou período."
    )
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
        value=f"R$ {preco:.2f}" if preco is not None else "N/A",
    )
with col2:
    change = info.get("change_percent")
    st.metric(
        label="Variação",
        value=f"{change:.2f}%" if change is not None else "N/A",
        delta=f"{change:.2f}%" if change is not None else None,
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
        value=info.get("sector") or "N/A",
    )

st.caption(f"**{info.get('long_name', ticker)}**")

# ──────────────────────────────────────────────
# Indicadores técnicos
# ──────────────────────────────────────────────
df = add_all_indicators(df)


def _fmt_price(value: float) -> str:
    """Formata um preço em reais, tratando valores ausentes (NaN)."""
    return f"R$ {value:.2f}" if pd.notna(value) else "N/A"


# Métricas de indicadores
sma20_val = df["SMA20"].iloc[-1]
sma50_val = df["SMA50"].iloc[-1]

col_a, col_b, col_c = st.columns(3)
with col_a:
    st.metric("SMA 20", _fmt_price(sma20_val))
with col_b:
    st.metric("SMA 50", _fmt_price(sma50_val))
with col_c:
    if pd.notna(sma20_val) and pd.notna(sma50_val):
        tendencia = "🟢 Alta" if sma20_val > sma50_val else "🔴 Baixa"
    else:
        tendencia = "⚪ N/A"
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
    st.caption("⚠️ Isso é uma demonstração educacional. Mercado é imprevisível!")
else:
    st.warning("Dados insuficientes para previsão (mínimo de 30 dias necessários).")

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
close_val = df["Close"].iloc[-1]

if pd.notna(sma20_val) and pd.notna(sma50_val) and sma20_val > sma50_val:
    bullish_signals += 1
if pd.notna(close_val) and pd.notna(sma20_val) and close_val > sma20_val:
    bullish_signals += 1
if pd.notna(report["rsi_value"]) and 30 <= report["rsi_value"] <= 70:
    bullish_signals += 1
if (
    pd.notna(report["macd_value"])
    and pd.notna(report["signal_value"])
    and report["macd_value"] > report["signal_value"]
):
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
