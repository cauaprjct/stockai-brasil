"""Módulo de geração de insights automatizados."""

from __future__ import annotations

import pandas as pd


def analyze_trend(df: pd.DataFrame) -> str:
    """Analisa a tendência comparando SMA20 vs SMA50.

    Args:
        df: DataFrame com colunas SMA20 e SMA50.

    Returns:
        str: "🟢 Alta" se SMA20 > SMA50, "🔴 Baixa" se SMA20 < SMA50,
            ou "⚪ Indefinida" se não houver dados suficientes.
    """
    sma20 = df["SMA20"].iloc[-1]
    sma50 = df["SMA50"].iloc[-1]

    if pd.isna(sma20) or pd.isna(sma50):
        return "⚪ Indefinida"
    if sma20 > sma50:
        return "🟢 Alta"
    return "🔴 Baixa"


def analyze_momentum(df: pd.DataFrame) -> str:
    """Analisa o momentum comparando preço atual vs SMA20.

    Args:
        df: DataFrame com colunas Close e SMA20.

    Returns:
        str: Insight sobre momentum.
    """
    preco_atual = df["Close"].iloc[-1]
    sma20 = df["SMA20"].iloc[-1]

    if pd.isna(preco_atual) or pd.isna(sma20) or sma20 == 0:
        return "⚪ Momentum indefinido (dados insuficientes)"

    # Garantir que são valores escalares
    preco_atual = float(preco_atual)
    sma20 = float(sma20)

    if preco_atual > sma20:
        diff_pct = ((preco_atual - sma20) / sma20) * 100
        return (
            f"📈 Preço está **acima** da SMA20 (+{diff_pct:.1f}%) "
            f"→ possível momentum de alta"
        )
    else:
        diff_pct = ((sma20 - preco_atual) / sma20) * 100
        return (
            f"📉 Preço está **abaixo** da SMA20 (-{diff_pct:.1f}%) "
            f"→ possível correção"
        )


def analyze_rsi(rsi_value: float) -> str:
    """Analisa o nível do RSI.

    Args:
        rsi_value: Valor atual do RSI (0-100).

    Returns:
        str: Insight sobre condição do RSI.
    """
    if pd.isna(rsi_value):
        return "⚪ RSI indisponível (dados insuficientes)"
    if rsi_value > 70:
        return f"🔴 RSI em **{rsi_value:.1f}** → Sobrecompra (possível correção)"
    elif rsi_value < 30:
        return f"🟢 RSI em **{rsi_value:.1f}** → Sobrevenda (possível recuperação)"
    return f"⚪ RSI em **{rsi_value:.1f}** → Neutro"


def analyze_macd_signal(macd: float, signal: float) -> str:
    """Analisa o sinal do MACD.

    Args:
        macd: Valor atual da linha MACD.
        signal: Valor atual da linha Signal.

    Returns:
        str: Insight sobre sinal MACD.
    """
    if pd.isna(macd) or pd.isna(signal):
        return "⚪ MACD indisponível (dados insuficientes)"
    if macd > signal:
        return f"🟢 MACD ({macd:.2f}) > Signal ({signal:.2f}) → Sinal de **compra**"
    return f"🔴 MACD ({macd:.2f}) < Signal ({signal:.2f}) → Sinal de **venda**"


def analyze_bollinger(df: pd.DataFrame) -> str:
    """Analisa a posição do preço em relação às Bandas de Bollinger.

    Args:
        df: DataFrame com colunas Close, BB_Upper, BB_Lower.

    Returns:
        str: Insight sobre posição nas bandas.
    """
    close = df["Close"].iloc[-1]
    upper = df["BB_Upper"].iloc[-1]
    lower = df["BB_Lower"].iloc[-1]

    if pd.isna(close) or pd.isna(upper) or pd.isna(lower):
        return "⚪ Bandas de Bollinger indisponíveis (dados insuficientes)"
    if close >= upper:
        return "🔴 Preço tocou a **banda superior** → possível sobrecompra"
    elif close <= lower:
        return "🟢 Preço tocou a **banda inferior** → possível sobrevenda"
    return "⚪ Preço dentro das bandas de Bollinger → Normal"


def generate_full_report(df: pd.DataFrame) -> dict:
    """Gera relatório completo com todos os insights.

    Args:
        df: DataFrame com todos os indicadores calculados.

    Returns:
        dict: Relatório com chaves:
            - tendencia: str
            - momentum: str
            - rsi: str
            - macd: str
            - bollinger: str
            - rsi_value: float
            - macd_value: float
            - signal_value: float
    """
    rsi_value = df["RSI14"].iloc[-1]
    macd_value = df["MACD"].iloc[-1]
    signal_value = df["MACD_Signal"].iloc[-1]

    return {
        "tendencia": analyze_trend(df),
        "momentum": analyze_momentum(df),
        "rsi": analyze_rsi(rsi_value),
        "macd": analyze_macd_signal(macd_value, signal_value),
        "bollinger": analyze_bollinger(df),
        "rsi_value": rsi_value,
        "macd_value": macd_value,
        "signal_value": signal_value,
    }
