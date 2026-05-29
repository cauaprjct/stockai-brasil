"""Módulo de coleta e processamento de dados de ações da B3."""

from __future__ import annotations

import logging

import pandas as pd
import yfinance as yf
import streamlit as st

logger = logging.getLogger(__name__)

VALID_TICKERS: list[str] = [
    "PETR4.SA",
    "VALE3.SA",
    "ITUB4.SA",
    "BBAS3.SA",
    "BBDC4.SA",
    "ABEV3.SA",
    "WEGE3.SA",
    "RENT3.SA",
    "SUZB3.SA",
    "ELET3.SA",
]


OHLC_COLUMNS: list[str] = ["Open", "High", "Low", "Close"]


def get_valid_tickers() -> list[str]:
    """Retorna a lista pré-definida de tickers brasileiros populares.

    Returns:
        list[str]: Lista de tickers no formato yfinance (com sufixo .SA).
    """
    return VALID_TICKERS


def _clean_ohlcv(df: pd.DataFrame) -> pd.DataFrame:
    """Remove linhas inválidas ou incompletas do DataFrame de cotações.

    Quando o pregão está aberto, o yfinance retorna uma "barra ao vivo" para
    o dia corrente com Open/High/Low/Volume zerados (apenas Close válido).
    Essa barra quebra o candlestick e distorce os indicadores técnicos.

    Esta função:
        - Converte as colunas OHLCV para numérico.
        - Remove linhas com NaN em qualquer coluna OHLC.
        - Remove linhas com preços <= 0 (sentinela de barra incompleta).

    Args:
        df: DataFrame com colunas Open, High, Low, Close (e idealmente Volume).

    Returns:
        pd.DataFrame: DataFrame somente com barras completas e válidas.
    """
    present_ohlc = [col for col in OHLC_COLUMNS if col in df.columns]
    if not present_ohlc:
        return df

    numeric_cols = present_ohlc + (["Volume"] if "Volume" in df.columns else [])
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Remover barras sem todos os preços OHLC.
    df = df.dropna(subset=present_ohlc)

    # Remover barras com preços inválidos (<= 0), típicas de pregão aberto.
    valid_mask = (df[present_ohlc] > 0).all(axis=1)
    df = df[valid_mask]

    return df.reset_index(drop=True)


@st.cache_data(ttl=3600)
def download_data(ticker: str, period: str = "1y") -> pd.DataFrame | None:
    """Baixa dados históricos de um ticker via yfinance.

    Args:
        ticker: Símbolo do ativo (ex: "PETR4.SA").
        period: Período dos dados históricos.
            Opções: 1mo, 3mo, 6mo, 1y, 2y, 5y.

    Returns:
        pd.DataFrame | None: DataFrame com colunas Open, High, Low,
            Close, Volume e Date index. Retorna None em caso de erro.
    """
    try:
        df = yf.download(ticker, period=period, progress=False)

        if df.empty:
            logger.warning(f"Nenhum dado retornado para {ticker} (período: {period})")
            return None

        # yfinance pode retornar colunas MultiIndex — achatar para 1 nível
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.droplevel(1)

        # Garantir que o index é datetime
        if not isinstance(df.index, pd.DatetimeIndex):
            df.index = pd.to_datetime(df.index)

        df = df.reset_index()
        df = df.rename(columns={"index": "Date", "Date": "Date"})

        # Garantir que Date é datetime
        df["Date"] = pd.to_datetime(df["Date"])

        # Remover barras incompletas (ex.: pregão aberto com OHLC zerado)
        df = _clean_ohlcv(df)

        if df.empty:
            logger.warning(
                f"Dados de {ticker} ficaram vazios após limpeza (período: {period})"
            )
            return None

        return df

    except Exception as exc:
        logger.error(f"Erro ao baixar dados de {ticker}: {exc}")
        return None


@st.cache_data(ttl=3600)
def get_ticker_info(ticker: str) -> dict:
    """Obtém informações em tempo real de um ticker via yfinance.

    Args:
        ticker: Símbolo do ativo (ex: "PETR4.SA").

    Returns:
        dict: Dicionário com informações do ativo:
            - price: Preço atual (float)
            - change_percent: Variação percentual (float)
            - volume: Volume negociado (int)
            - market_cap: Valor de mercado (float)
            - sector: Setor econômico (str)
            - long_name: Nome completo da empresa (str)
    """
    info: dict = {}

    try:
        ticker_obj = yf.Ticker(ticker)
        raw_info = ticker_obj.info

        info = {
            "price": raw_info.get("regularMarketPrice"),
            "change_percent": raw_info.get("regularMarketChangePercent", 0.0),
            "volume": raw_info.get("regularMarketVolume"),
            "market_cap": raw_info.get("marketCap"),
            "sector": raw_info.get("sector", "N/A"),
            "long_name": raw_info.get("longName", ticker),
        }

    except Exception as exc:
        logger.error(f"Erro ao obter informações de {ticker}: {exc}")

    return info
