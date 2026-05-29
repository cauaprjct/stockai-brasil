"""Testes unitários para o módulo src/data.py."""

import pandas as pd

from src.data import (
    get_valid_tickers,
    download_data,
    get_ticker_info,
    _clean_ohlcv,
)


class TestGetValidTickers:
    """Testes para get_valid_tickers()."""

    def test_retorna_lista_nao_vazia(self):
        """get_valid_tickers() deve retornar uma lista com elementos."""
        tickers = get_valid_tickers()
        assert len(tickers) > 0

    def test_tickers_conhecidos(self):
        """Lista deve conter tickers brasileiros conhecidos."""
        tickers = get_valid_tickers()
        assert "PETR4.SA" in tickers
        assert "VALE3.SA" in tickers
        assert "ITUB4.SA" in tickers

    def test_todos_com_sufixo_sa(self):
        """Todos os tickers devem ter sufixo .SA."""
        tickers = get_valid_tickers()
        assert all(t.endswith(".SA") for t in tickers)


class TestDownloadData:
    """Testes para download_data()."""

    def test_download_ticker_valido(self):
        """download_data() deve retornar DataFrame para ticker válido."""
        df = download_data("PETR4.SA", period="5d")
        assert df is not None
        assert not df.empty
        assert "Date" in df.columns
        assert "Close" in df.columns
        assert "Open" in df.columns
        assert "High" in df.columns
        assert "Low" in df.columns
        assert "Volume" in df.columns

    def test_download_ticker_invalido(self):
        """download_data() deve retornar None para ticker inválido."""
        df = download_data("INVALIDO999.SA", period="5d")
        assert df is None

    def test_dataframe_tem_linhas(self):
        """DataFrame retornado deve ter pelo menos 1 linha."""
        df = download_data("VALE3.SA", period="5d")
        assert df is not None
        assert len(df) >= 1


class TestGetTickerInfo:
    """Testes para get_ticker_info()."""

    def test_info_retorna_dict(self):
        """get_ticker_info() deve retornar um dict."""
        info = get_ticker_info("PETR4.SA")
        assert isinstance(info, dict)

    def test_info_tem_chaves_esperadas(self):
        """Dict deve conter chaves esperadas."""
        info = get_ticker_info("PETR4.SA")
        chaves_esperadas = {
            "price",
            "change_percent",
            "volume",
            "market_cap",
            "sector",
            "long_name",
        }
        assert chaves_esperadas.issubset(info.keys())

    def test_info_ticker_invalido(self):
        """get_ticker_info() com ticker inválido retorna dict com valores None."""
        info = get_ticker_info("INVALIDO999.SA")
        assert isinstance(info, dict)
        # Deve retornar dict, mas com valores None ou padrão
        assert info.get("long_name") is not None or info.get("price") is None


class TestCleanOhlcv:
    """Testes para _clean_ohlcv() (não dependem de rede)."""

    def test_remove_barra_com_ohlc_zerado(self):
        """Barra de pregão aberto (OHLC zerado) deve ser removida."""
        df = pd.DataFrame(
            {
                "Date": pd.date_range("2025-01-01", periods=3, freq="D"),
                "Open": [10.0, 11.0, 0.0],
                "High": [10.5, 11.5, 0.0],
                "Low": [9.5, 10.5, 0.0],
                "Close": [10.2, 11.2, 11.3],
                "Volume": [1000, 2000, 0],
            }
        )
        cleaned = _clean_ohlcv(df)
        assert len(cleaned) == 2
        assert (cleaned[["Open", "High", "Low", "Close"]] > 0).all().all()

    def test_remove_linhas_com_nan(self):
        """Barras com NaN em colunas OHLC devem ser removidas."""
        df = pd.DataFrame(
            {
                "Date": pd.date_range("2025-01-01", periods=3, freq="D"),
                "Open": [10.0, None, 12.0],
                "High": [10.5, 11.5, 12.5],
                "Low": [9.5, 10.5, 11.5],
                "Close": [10.2, 11.2, 12.2],
                "Volume": [1000, 2000, 3000],
            }
        )
        cleaned = _clean_ohlcv(df)
        assert len(cleaned) == 2

    def test_index_resetado(self):
        """O DataFrame limpo deve ter o index resetado (0..n-1)."""
        df = pd.DataFrame(
            {
                "Date": pd.date_range("2025-01-01", periods=3, freq="D"),
                "Open": [10.0, 11.0, 0.0],
                "High": [10.5, 11.5, 0.0],
                "Low": [9.5, 10.5, 0.0],
                "Close": [10.2, 11.2, 11.3],
                "Volume": [1000, 2000, 0],
            }
        )
        cleaned = _clean_ohlcv(df)
        assert list(cleaned.index) == list(range(len(cleaned)))

    def test_dados_validos_preservados(self):
        """Barras totalmente válidas não devem ser removidas."""
        df = pd.DataFrame(
            {
                "Date": pd.date_range("2025-01-01", periods=3, freq="D"),
                "Open": [10.0, 11.0, 12.0],
                "High": [10.5, 11.5, 12.5],
                "Low": [9.5, 10.5, 11.5],
                "Close": [10.2, 11.2, 12.2],
                "Volume": [1000, 2000, 3000],
            }
        )
        cleaned = _clean_ohlcv(df)
        assert len(cleaned) == 3
