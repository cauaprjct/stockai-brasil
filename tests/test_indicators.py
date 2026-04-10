"""Testes unitários para o módulo src/indicators.py."""

import numpy as np
import pandas as pd
import pytest

from src.indicators import (
    calculate_sma,
    calculate_ema,
    calculate_rsi,
    calculate_macd,
    calculate_bollinger_bands,
    add_all_indicators,
)


@pytest.fixture
def sample_prices():
    """Cria uma série de preços simulada para testes."""
    return pd.Series(
        [
            100,
            102,
            101,
            103,
            105,
            104,
            106,
            108,
            107,
            109,
            111,
            110,
            112,
            114,
            113,
            115,
            117,
            116,
            118,
            120,
            119,
            121,
            123,
            122,
            124,
            126,
            125,
            127,
            129,
            128,
        ],
        name="Close",
    )


@pytest.fixture
def sample_dataframe(sample_prices):
    """Cria um DataFrame simulado para testes de indicadores."""
    df = pd.DataFrame({"Close": sample_prices})
    df["Date"] = pd.date_range("2025-01-01", periods=len(df), freq="D")
    return df


class TestSMA:
    """Testes para calculate_sma()."""

    def test_sma_window_3(self, sample_prices):
        """SMA com janela 3 deve retornar valores corretos."""
        sma = calculate_sma(sample_prices, window=3)
        # Primeiro valor válido é na posição 2 (média de 100, 102, 101)
        assert sma.iloc[2] == pytest.approx((100 + 102 + 101) / 3)

    def test_sma_tem_nans_iniciais(self, sample_prices):
        """SMA deve ter NaNs nas primeiras posições."""
        sma = calculate_sma(sample_prices, window=5)
        assert sma.iloc[:3].isna().all()
        assert not pd.isna(sma.iloc[4])

    def test_sma_valor_conhecido(self, sample_prices):
        """Validar valor SMA com cálculo manual."""
        sma = calculate_sma(sample_prices, window=2)
        expected = (100 + 102) / 2
        assert sma.iloc[1] == pytest.approx(expected)


class TestEMA:
    """Testes para calculate_ema()."""

    def test_ema_retorna_serie(self, sample_prices):
        """EMA deve retornar uma pd.Series."""
        ema = calculate_ema(sample_prices, window=5)
        assert isinstance(ema, pd.Series)
        assert len(ema) == len(sample_prices)

    def test_ema_sem_nans(self, sample_prices):
        """EMA não deve ter NaNs (usa ajuste exponencial)."""
        ema = calculate_ema(sample_prices, window=5)
        assert not ema.isna().any()


class TestRSI:
    """Testes para calculate_rsi()."""

    def test_rsi_entre_0_e_100(self, sample_prices):
        """RSI deve estar sempre entre 0 e 100."""
        rsi = calculate_rsi(sample_prices, window=14)
        valid_rsi = rsi.dropna()
        assert (valid_rsi >= 0).all()
        assert (valid_rsi <= 100).all()

    def test_rsi_tendencia_alta(self):
        """RSI em tendência de alta deve estar acima de 50."""
        # Preços subindo consistentemente
        prices = pd.Series(
            [
                100,
                101,
                102,
                103,
                104,
                105,
                106,
                107,
                108,
                109,
                110,
                111,
                112,
                113,
                114,
                115,
            ]
        )
        rsi = calculate_rsi(prices, window=14)
        last_rsi = rsi.dropna().iloc[-1]
        assert last_rsi > 50

    def test_rsi_valores_validos(self, sample_prices):
        """RSI deve retornar valores numéricos válidos."""
        rsi = calculate_rsi(sample_prices, window=14)
        assert np.isfinite(rsi.dropna()).all()


class TestMACD:
    """Testes para calculate_macd()."""

    def test_macd_retorna_3_valores(self, sample_prices):
        """MACD deve retornar 3 séries: line, signal, histogram."""
        macd_line, signal_line, histogram = calculate_macd(sample_prices)
        assert len(macd_line) == len(sample_prices)
        assert len(signal_line) == len(sample_prices)
        assert len(histogram) == len(sample_prices)

    def test_macd_histogram_soma(self, sample_prices):
        """MACD Histogram = MACD Line - Signal Line."""
        macd_line, signal_line, histogram = calculate_macd(sample_prices)
        diff = macd_line - signal_line
        # Comparar valores não-NaN
        valid_mask = histogram.notna() & diff.notna()
        if valid_mask.any():
            assert histogram[valid_mask].values == pytest.approx(
                diff[valid_mask].values, rel=1e-6
            )


class TestBollingerBands:
    """Testes para calculate_bollinger_bands()."""

    def test_bollinger_retorna_3_valores(self, sample_prices):
        """Deve retornar upper, middle, lower bands."""
        upper, middle, lower = calculate_bollinger_bands(sample_prices)
        assert len(upper) == len(sample_prices)
        assert len(middle) == len(sample_prices)
        assert len(lower) == len(sample_prices)

    def test_bollinger_ordem_correta(self, sample_prices):
        """Upper > Middle > Lower."""
        upper, middle, lower = calculate_bollinger_bands(sample_prices)
        valid_mask = upper.notna() & middle.notna() & lower.notna()
        if valid_mask.any():
            assert (upper[valid_mask] > middle[valid_mask]).all()
            assert (middle[valid_mask] > lower[valid_mask]).all()


class TestAddAllIndicators:
    """Testes para add_all_indicators()."""

    def test_adiciona_colunas_esperadas(self, sample_dataframe):
        """Deve adicionar todas as colunas de indicadores."""
        df = add_all_indicators(sample_dataframe)
        colunas_esperadas = {
            "SMA20",
            "SMA50",
            "RSI14",
            "MACD",
            "MACD_Signal",
            "MACD_Histogram",
            "BB_Upper",
            "BB_Middle",
            "BB_Lower",
        }
        assert colunas_esperadas.issubset(df.columns)

    def test_nao_modifica_original(self, sample_dataframe):
        """Não deve modificar o DataFrame original."""
        original_cols = set(sample_dataframe.columns)
        _ = add_all_indicators(sample_dataframe)
        assert set(sample_dataframe.columns) == original_cols

    def test_dataframe_saida_tem_mais_colunas(self, sample_dataframe):
        """DataFrame de saída deve ter mais colunas que o original."""
        df = add_all_indicators(sample_dataframe)
        assert len(df.columns) > len(sample_dataframe.columns)
