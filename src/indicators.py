"""Módulo de cálculo de indicadores técnicos."""

from __future__ import annotations

import pandas as pd


def calculate_sma(series: pd.Series, window: int) -> pd.Series:
    """Calcula a Simple Moving Average (SMA).

    Args:
        series: Série de preços (ex: Close).
        window: Período da média móvel.

    Returns:
        pd.Series: Série com os valores da SMA.
    """
    return series.rolling(window=window).mean()


def calculate_ema(series: pd.Series, window: int) -> pd.Series:
    """Calcula a Exponential Moving Average (EMA).

    Args:
        series: Série de preços (ex: Close).
        window: Período da média móvel exponencial.

    Returns:
        pd.Series: Série com os valores da EMA.
    """
    return series.ewm(span=window, adjust=False).mean()


def calculate_rsi(series: pd.Series, window: int = 14) -> pd.Series:
    """Calcula o Relative Strength Index (RSI).

    Fórmula: RSI = 100 - (100 / (1 + RS))
    onde RS = avg_gain / avg_loss

    Args:
        series: Série de preços (ex: Close).
        window: Período padrão (default 14).

    Returns:
        pd.Series: Série com os valores do RSI (0-100).
    """
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.ewm(alpha=1 / window, min_periods=window, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / window, min_periods=window, adjust=False).mean()

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))

    return rsi


def calculate_macd(
    series: pd.Series,
    fast: int = 12,
    slow: int = 26,
    signal: int = 9,
) -> tuple[pd.Series, pd.Series, pd.Series]:
    """Calcula o Moving Average Convergence Divergence (MACD).

    Args:
        series: Série de preços (ex: Close).
        fast: Período da EMA rápida (default 12).
        slow: Período da EMA lenta (default 26).
        signal: Período da linha de sinal (default 9).

    Returns:
        tuple: (macd_line, signal_line, histogram)
    """
    ema_fast = calculate_ema(series, fast)
    ema_slow = calculate_ema(series, slow)

    macd_line = ema_fast - ema_slow
    signal_line = calculate_ema(macd_line, signal)
    histogram = macd_line - signal_line

    return macd_line, signal_line, histogram


def calculate_bollinger_bands(
    series: pd.Series,
    window: int = 20,
    num_std: float = 2.0,
) -> tuple[pd.Series, pd.Series, pd.Series]:
    """Calcula as Bandas de Bollinger.

    Args:
        series: Série de preços (ex: Close).
        window: Período da média móvel (default 20).
        num_std: Número de desvios padrão (default 2.0).

    Returns:
        tuple: (upper_band, middle_band, lower_band)
    """
    middle_band = calculate_sma(series, window)
    std = series.rolling(window=window).std()

    upper_band = middle_band + (std * num_std)
    lower_band = middle_band - (std * num_std)

    return upper_band, middle_band, lower_band


def add_all_indicators(df: pd.DataFrame) -> pd.DataFrame:
    """Adiciona todos os indicadores técnicos a um DataFrame.

    Indicadores adicionados:
        - SMA20, SMA50
        - RSI14
        - MACD (macd_line, macd_signal, macd_histogram)
        - Bollinger Bands (bb_upper, bb_middle, bb_lower)

    Args:
        df: DataFrame com coluna 'Close'.

    Returns:
        pd.DataFrame: DataFrame enriquecido com indicadores.
    """
    df = df.copy()

    # Moving Averages
    df["SMA20"] = calculate_sma(df["Close"], 20)
    df["SMA50"] = calculate_sma(df["Close"], 50)

    # RSI
    df["RSI14"] = calculate_rsi(df["Close"], 14)

    # MACD
    macd_line, signal_line, histogram = calculate_macd(df["Close"])
    df["MACD"] = macd_line
    df["MACD_Signal"] = signal_line
    df["MACD_Histogram"] = histogram

    # Bollinger Bands
    upper, middle, lower = calculate_bollinger_bands(df["Close"])
    df["BB_Upper"] = upper
    df["BB_Middle"] = middle
    df["BB_Lower"] = lower

    return df
