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


def get_valid_tickers() -> list[str]:
    """Retorna a lista pré-definida de tickers brasileiros populares.

    Returns:
        list[str]: Lista de tickers no formato yfinance (com sufixo .SA).
    """
    return VALID_TICKERS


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
