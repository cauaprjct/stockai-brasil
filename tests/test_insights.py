"""Testes unitários para o módulo src/insights.py."""

import pandas as pd
import pytest

from src.insights import (
    analyze_trend,
    analyze_momentum,
    analyze_rsi,
    analyze_macd_signal,
    analyze_bollinger,
    generate_full_report,
)


@pytest.fixture
def df_bullish():
    """DataFrame com cenário bullish (alta)."""
    dates = pd.date_range("2025-01-01", periods=60, freq="B")
    return pd.DataFrame(
        {
            "Date": dates,
            "Close": [100 + i for i in range(60)],
            "SMA20": [99 + i for i in range(60)],
            "SMA50": [98 + i * 0.9 for i in range(60)],
            "RSI14": [55.0] * 60,
            "MACD": [0.5] * 60,
            "MACD_Signal": [0.3] * 60,
            "BB_Upper": [165.0] * 60,
            "BB_Lower": [95.0] * 60,
        }
    )


@pytest.fixture
def df_bearish():
    """DataFrame com cenário bearish (baixa)."""
    dates = pd.date_range("2025-01-01", periods=60, freq="B")
    return pd.DataFrame(
        {
            "Date": dates,
            "Close": [100 - i for i in range(60)],
            "SMA20": [101 - i for i in range(60)],
            "SMA50": [102 - i * 0.9 for i in range(60)],
            "RSI14": [25.0] * 60,
            "MACD": [-0.5] * 60,
            "MACD_Signal": [-0.3] * 60,
            "BB_Upper": [95.0] * 60,
            "BB_Lower": [35.0] * 60,
        }
    )


class TestAnalyzeTrend:
    """Testes para analyze_trend()."""

    def test_tendencia_alta(self, df_bullish):
        """SMA20 > SMA50 deve retornar 🟢 Alta."""
        result = analyze_trend(df_bullish)
        assert "🟢" in result
        assert "Alta" in result

    def test_tendencia_baixa(self, df_bearish):
        """SMA20 < SMA50 deve retornar 🔴 Baixa."""
        result = analyze_trend(df_bearish)
        assert "🔴" in result
        assert "Baixa" in result


class TestAnalyzeMomentum:
    """Testes para analyze_momentum()."""

    def test_momentum_alta(self, df_bullish):
        """Preço > SMA20 deve indicar alta."""
        result = analyze_momentum(df_bullish)
        assert "acima" in result

    def test_momentum_baixa(self, df_bearish):
        """Preço < SMA20 deve indicar baixa."""
        result = analyze_momentum(df_bearish)
        assert "abaixo" in result


class TestAnalyzeRSI:
    """Testes para analyze_rsi()."""

    def test_sobrecompra(self):
        """RSI > 70 deve indicar sobrecompra."""
        result = analyze_rsi(80.0)
        assert "Sobrecompra" in result

    def test_sobrevenda(self):
        """RSI < 30 deve indicar sobrevenda."""
        result = analyze_rsi(20.0)
        assert "Sobrevenda" in result

    def test_neutro(self):
        """RSI entre 30-70 deve indicar neutro."""
        result = analyze_rsi(50.0)
        assert "Neutro" in result


class TestAnalyzeMACD:
    """Testes para analyze_macd_signal()."""

    def test_sinal_compra(self):
        """MACD > Signal deve indicar compra."""
        result = analyze_macd_signal(0.5, 0.3)
        assert "compra" in result.lower()

    def test_sinal_venda(self):
        """MACD < Signal deve indicar venda."""
        result = analyze_macd_signal(-0.5, -0.3)
        assert "venda" in result.lower()


class TestAnalyzeBollinger:
    """Testes para analyze_bollinger()."""

    def test_preco_na_banda_superior(self):
        """Preço >= banda superior deve indicar sobrecompra."""
        df = pd.DataFrame(
            {
                "Close": [110.0],
                "BB_Upper": [110.0],
                "BB_Lower": [90.0],
            }
        )
        result = analyze_bollinger(df)
        assert "banda superior" in result.lower()

    def test_preco_na_banda_inferior(self):
        """Preço <= banda inferior deve indicar sobrevenda."""
        df = pd.DataFrame(
            {
                "Close": [85.0],
                "BB_Upper": [110.0],
                "BB_Lower": [90.0],
            }
        )
        result = analyze_bollinger(df)
        assert "banda inferior" in result.lower()

    def test_preco_dentro_bandas(self):
        """Preço dentro das bandas deve indicar normal."""
        df = pd.DataFrame(
            {
                "Close": [100.0],
                "BB_Upper": [110.0],
                "BB_Lower": [90.0],
            }
        )
        result = analyze_bollinger(df)
        assert "Normal" in result


class TestGenerateFullReport:
    """Testes para generate_full_report()."""

    def test_retorna_dict_com_chaves(self, df_bullish):
        """Deve retornar dict com todas as chaves esperadas."""
        report = generate_full_report(df_bullish)
        chaves_esperadas = {
            "tendencia",
            "momentum",
            "rsi",
            "macd",
            "bollinger",
            "rsi_value",
            "macd_value",
            "signal_value",
        }
        assert chaves_esperadas.issubset(report.keys())

    def test_valores_numericos_validos(self, df_bullish):
        """Valores numéricos devem ser floats válidos."""
        report = generate_full_report(df_bullish)
        assert isinstance(report["rsi_value"], float)
        assert isinstance(report["macd_value"], float)
        assert isinstance(report["signal_value"], float)

    def test_tendencia_alta_no_report(self, df_bullish):
        """Relatório deve conter tendência de alta para df bullish."""
        report = generate_full_report(df_bullish)
        assert "🟢" in report["tendencia"]


class TestInsightsNaNSafe:
    """Garante que os insights lidam com NaN (períodos curtos)."""

    def test_trend_indefinida_com_nan(self):
        """SMA50 NaN deve resultar em tendência indefinida, não 'Baixa'."""
        df = pd.DataFrame(
            {
                "SMA20": [float("nan")],
                "SMA50": [float("nan")],
            }
        )
        result = analyze_trend(df)
        assert "Indefinida" in result

    def test_rsi_nan(self):
        """RSI NaN deve retornar mensagem de indisponível."""
        result = analyze_rsi(float("nan"))
        assert "indisponível" in result.lower()

    def test_macd_nan(self):
        """MACD NaN deve retornar mensagem de indisponível."""
        result = analyze_macd_signal(float("nan"), float("nan"))
        assert "indisponível" in result.lower()

    def test_momentum_nan(self):
        """Momentum com SMA20 NaN deve retornar indefinido."""
        df = pd.DataFrame({"Close": [100.0], "SMA20": [float("nan")]})
        result = analyze_momentum(df)
        assert "indefinido" in result.lower()
