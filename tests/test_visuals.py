"""Testes unitários para o módulo src/visuals.py."""

import pandas as pd
import plotly.graph_objects as go
import pytest

from src.visuals import (
    plot_candlestick,
    plot_volume,
    plot_sma,
    plot_rsi,
    plot_macd,
    plot_bollinger_bands,
)


@pytest.fixture
def df_completo():
    """DataFrame completo com todos os indicadores para testes."""
    dates = pd.date_range("2025-01-01", periods=60, freq="D")
    df = pd.DataFrame(
        {
            "Date": dates,
            "Open": [100 + i * 0.5 for i in range(60)],
            "High": [102 + i * 0.5 for i in range(60)],
            "Low": [99 + i * 0.5 for i in range(60)],
            "Close": [101 + i * 0.5 for i in range(60)],
            "Volume": [1000000 + i * 10000 for i in range(60)],
            "SMA20": [100 + i * 0.45 for i in range(60)],
            "SMA50": [99 + i * 0.4 for i in range(60)],
            "RSI14": [50 + (i % 30) for i in range(60)],
            "MACD": [i * 0.1 for i in range(60)],
            "MACD_Signal": [i * 0.08 for i in range(60)],
            "MACD_Histogram": [i * 0.02 for i in range(60)],
            "BB_Upper": [105 + i * 0.5 for i in range(60)],
            "BB_Middle": [101 + i * 0.5 for i in range(60)],
            "BB_Lower": [97 + i * 0.5 for i in range(60)],
        }
    )
    return df


class TestPlotCandlestick:
    """Testes para plot_candlestick()."""

    def test_retorna_figure(self, df_completo):
        """Deve retornar um go.Figure."""
        fig = plot_candlestick(df_completo, "PETR4.SA")
        assert isinstance(fig, go.Figure)

    def test_tem_traces(self, df_completo):
        """Deve ter pelo menos 1 trace."""
        fig = plot_candlestick(df_completo, "PETR4.SA")
        assert len(fig.data) >= 1

    def test_titulo_contem_ticker(self, df_completo):
        """Título deve conter o ticker."""
        fig = plot_candlestick(df_completo, "VALE3.SA")
        assert "VALE3.SA" in fig.layout.title.text


class TestPlotVolume:
    """Testes para plot_volume()."""

    def test_retorna_figure(self, df_completo):
        """Deve retornar um go.Figure."""
        fig = plot_volume(df_completo)
        assert isinstance(fig, go.Figure)

    def test_tem_bar_trace(self, df_completo):
        """Deve ter um trace de barras."""
        fig = plot_volume(df_completo)
        assert any(trace.type == "bar" for trace in fig.data)


class TestPlotSMA:
    """Testes para plot_sma()."""

    def test_retorna_figure(self, df_completo):
        """Deve retornar um go.Figure."""
        fig = plot_sma(df_completo)
        assert isinstance(fig, go.Figure)

    def test_tem_3_traces(self, df_completo):
        """Deve ter 3 traces: Close, SMA20, SMA50."""
        fig = plot_sma(df_completo)
        assert len(fig.data) == 3


class TestPlotRSI:
    """Testes para plot_rsi()."""

    def test_retorna_figure(self, df_completo):
        """Deve retornar um go.Figure."""
        fig = plot_rsi(df_completo)
        assert isinstance(fig, go.Figure)

    def test_eixo_y_limitado_0_100(self, df_completo):
        """Eixo Y deve estar limitado entre 0 e 100."""
        fig = plot_rsi(df_completo)
        assert tuple(fig.layout.yaxis.range) == (0, 100)


class TestPlotMACD:
    """Testes para plot_macd()."""

    def test_retorna_figure(self, df_completo):
        """Deve retornar um go.Figure."""
        fig = plot_macd(df_completo)
        assert isinstance(fig, go.Figure)

    def test_tem_3_traces(self, df_completo):
        """Deve ter 3 traces: histogram, MACD, Signal."""
        fig = plot_macd(df_completo)
        assert len(fig.data) == 3


class TestPlotBollingerBands:
    """Testes para plot_bollinger_bands()."""

    def test_retorna_figure(self, df_completo):
        """Deve retornar um go.Figure."""
        fig = plot_bollinger_bands(df_completo)
        assert isinstance(fig, go.Figure)

    def test_tem_4_traces(self, df_completo):
        """Deve ter 4 traces: upper, lower, fill, close, middle."""
        fig = plot_bollinger_bands(df_completo)
        assert len(fig.data) >= 4
