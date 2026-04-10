"""Módulo de visualizações gráficas com Plotly."""

from __future__ import annotations

import plotly.graph_objects as go
import pandas as pd


def plot_candlestick(df: pd.DataFrame, ticker: str) -> go.Figure:
    """Cria um gráfico de candlestick com volume.

    Args:
        df: DataFrame com colunas Date, Open, High, Low, Close, Volume.
        ticker: Símbolo do ativo para o título.

    Returns:
        go.Figure: Figura Plotly com candlestick + volume.
    """
    fig = go.Figure()

    # Candlestick
    fig.add_trace(
        go.Candlestick(
            x=df["Date"],
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            name="Preço",
            increasing_line_color="#00D4AA",
            decreasing_line_color="#FF4B4B",
        )
    )

    fig.update_layout(
        title=f"{ticker} — Gráfico de Preço",
        xaxis_title="Data",
        yaxis_title="Preço (R$)",
        height=500,
        xaxis_rangeslider_visible=False,
        template="plotly_dark",
    )

    return fig


def plot_volume(df: pd.DataFrame) -> go.Figure:
    """Cria um gráfico de barras de volume com cores dinâmicas.

    Args:
        df: DataFrame com colunas Date, Close, Volume.

    Returns:
        go.Figure: Figura Plotly com barras de volume.
    """
    # Cor verde se fechou acima da abertura, vermelha caso contrário
    colors = [
        "#00D4AA" if df["Close"].iloc[i] >= df["Open"].iloc[i] else "#FF4B4B"
        for i in range(len(df))
    ]

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=df["Date"],
            y=df["Volume"],
            marker_color=colors,
            name="Volume",
        )
    )

    fig.update_layout(
        title="Volume Negociado",
        xaxis_title="Data",
        yaxis_title="Volume",
        height=250,
        template="plotly_dark",
    )

    return fig


def plot_sma(df: pd.DataFrame) -> go.Figure:
    """Cria um gráfico de preço com SMA20 e SMA50.

    Args:
        df: DataFrame com colunas Date, Close, SMA20, SMA50.

    Returns:
        go.Figure: Figura Plotly com Close + SMAs.
    """
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["Close"],
            name="Close",
            line=dict(color="#FAFAFA", width=1.5),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["SMA20"],
            name="SMA 20",
            line=dict(color="#00D4AA", width=1.5),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["SMA50"],
            name="SMA 50",
            line=dict(color="#FF8C00", width=1.5),
        )
    )

    fig.update_layout(
        title="Médias Móveis Simples (SMA)",
        xaxis_title="Data",
        yaxis_title="Preço (R$)",
        height=400,
        template="plotly_dark",
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
    )

    return fig


def plot_rsi(df: pd.DataFrame) -> go.Figure:
    """Cria um gráfico de RSI com zonas de sobrecompra/sobrevenda.

    Args:
        df: DataFrame com colunas Date, RSI14.

    Returns:
        go.Figure: Figura Plotly com RSI e zonas destacadas.
    """
    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["RSI14"],
            name="RSI 14",
            line=dict(color="#A78BFA", width=1.5),
        )
    )

    # Zona de sobrecompra (70-100)
    fig.add_hrect(
        y0=70,
        y1=100,
        fillcolor="#FF4B4B",
        opacity=0.15,
        line_width=0,
        annotation_text="Sobrecompra",
        annotation_position="top right",
    )

    # Zona de sobrevenda (0-30)
    fig.add_hrect(
        y0=0,
        y1=30,
        fillcolor="#00D4AA",
        opacity=0.15,
        line_width=0,
        annotation_text="Sobrevenda",
        annotation_position="bottom right",
    )

    # Linhas de referência
    fig.add_hline(y=70, line_dash="dash", line_color="#FF4B4B", opacity=0.6)
    fig.add_hline(y=30, line_dash="dash", line_color="#00D4AA", opacity=0.6)
    fig.add_hline(y=50, line_dash="dot", line_color="#888", opacity=0.4)

    fig.update_layout(
        title="Relative Strength Index (RSI)",
        xaxis_title="Data",
        yaxis_title="RSI",
        yaxis_range=[0, 100],
        height=350,
        template="plotly_dark",
    )

    return fig


def plot_macd(df: pd.DataFrame) -> go.Figure:
    """Cria um gráfico de MACD com linha de sinal e histogram.

    Args:
        df: DataFrame com colunas Date, MACD, MACD_Signal, MACD_Histogram.

    Returns:
        go.Figure: Figura Plotly com MACD.
    """
    fig = go.Figure()

    # Histograma
    bar_colors = ["#00D4AA" if v >= 0 else "#FF4B4B" for v in df["MACD_Histogram"]]
    fig.add_trace(
        go.Bar(
            x=df["Date"],
            y=df["MACD_Histogram"],
            name="Histogram",
            marker_color=bar_colors,
            opacity=0.5,
        )
    )

    # MACD Line
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["MACD"],
            name="MACD",
            line=dict(color="#3B82F6", width=1.5),
        )
    )

    # Signal Line
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["MACD_Signal"],
            name="Signal",
            line=dict(color="#F97316", width=1.5),
        )
    )

    fig.update_layout(
        title="MACD — Moving Average Convergence Divergence",
        xaxis_title="Data",
        yaxis_title="Valor",
        height=350,
        template="plotly_dark",
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
    )

    return fig


def plot_bollinger_bands(df: pd.DataFrame) -> go.Figure:
    """Cria um gráfico de preço com Bandas de Bollinger.

    Args:
        df: DataFrame com colunas Date, Close, BB_Upper, BB_Middle, BB_Lower.

    Returns:
        go.Figure: Figura Plotly com Bollinger Bands.
    """
    fig = go.Figure()

    # Banda superior
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["BB_Upper"],
            name="Banda Superior",
            line=dict(color="#FF4B4B", width=1, dash="dash"),
        )
    )

    # Banda inferior
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["BB_Lower"],
            name="Banda Inferior",
            line=dict(color="#00D4AA", width=1, dash="dash"),
            fill=None,
        )
    )

    # Preencher área entre bandas
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["BB_Lower"],
            name="Zona Bollinger",
            fill="tonexty",
            fillcolor="rgba(167, 139, 250, 0.1)",
            line=dict(width=0),
            showlegend=False,
        )
    )

    # Preço de fechamento
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["Close"],
            name="Close",
            line=dict(color="#FAFAFA", width=1.5),
        )
    )

    # Banda central (SMA 20)
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["BB_Middle"],
            name="SMA 20",
            line=dict(color="#FF8C00", width=1),
        )
    )

    fig.update_layout(
        title="Bandas de Bollinger",
        xaxis_title="Data",
        yaxis_title="Preço (R$)",
        height=450,
        template="plotly_dark",
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
    )

    return fig
