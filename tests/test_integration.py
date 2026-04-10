"""Testes de integração — fluxo completo do dashboard."""

from src.data import download_data, get_ticker_info
from src.indicators import add_all_indicators
from src.ml import (
    prepare_ml_data,
    train_linear_regression,
    predict_future_days,
    calculate_model_accuracy,
)
from src.insights import generate_full_report


class TestIntegracaoFluxoCompleto:
    """Testa o pipeline completo: download → indicadores → ML → insights."""

    def test_fluxo_petr4_1y(self):
        """Fluxo completo com PETR4 período 1y."""
        # 1. Download
        df = download_data("PETR4.SA", period="1y")
        assert df is not None
        assert not df.empty

        # 2. Indicadores
        df = add_all_indicators(df)
        assert "SMA20" in df.columns
        assert "RSI14" in df.columns
        assert "MACD" in df.columns

        # 3. ML
        X, y, df_ml = prepare_ml_data(df)
        model = train_linear_regression(X, y)
        pred_df = predict_future_days(model, df_ml, days=30)
        assert len(pred_df) == 30
        r2 = calculate_model_accuracy(model, X, y)
        assert 0 <= r2 <= 1

        # 4. Insights
        report = generate_full_report(df)
        assert "tendencia" in report
        assert "momentum" in report
        assert "rsi" in report

    def test_fluxo_vale3_6mo(self):
        """Fluxo completo com VALE3 período 6mo."""
        df = download_data("VALE3.SA", period="6mo")
        assert df is not None
        assert not df.empty

        df = add_all_indicators(df)
        assert "BB_Upper" in df.columns

        X, y, df_ml = prepare_ml_data(df)
        model = train_linear_regression(X, y)
        pred_df = predict_future_days(model, df_ml, days=30)
        assert len(pred_df) == 30

        report = generate_full_report(df)
        assert "macd" in report

    def test_fluxo_itub4_5y(self):
        """Fluxo completo com ITUB4 período 5y."""
        df = download_data("ITUB4.SA", period="5y")
        assert df is not None
        assert not df.empty

        df = add_all_indicators(df)
        assert "SMA50" in df.columns

        X, y, df_ml = prepare_ml_data(df)
        model = train_linear_regression(X, y)
        r2 = calculate_model_accuracy(model, X, y)
        assert r2 >= 0  # Modelo deve ter R² válido

        report = generate_full_report(df)
        assert "bollinger" in report

    def test_multiplos_periodos(self):
        """Testar mesmos dados com períodos diferentes."""
        tickers_periods = [
            ("WEGE3.SA", "3mo"),
            ("WEGE3.SA", "1y"),
        ]

        for ticker, period in tickers_periods:
            df = download_data(ticker, period=period)
            assert df is not None, f"Falha para {ticker} ({period})"
            assert not df.empty

            df = add_all_indicators(df)
            assert "RSI14" in df.columns

    def test_info_e_dados_consistentes(self):
        """Info do ticker e dados históricos devem ser consistentes."""
        ticker = "BBAS3.SA"

        # Info em tempo real
        info = get_ticker_info(ticker)
        assert isinstance(info, dict)
        assert "price" in info

        # Dados históricos
        df = download_data(ticker, period="1mo")
        assert df is not None
        assert "Close" in df.columns

        # O preço atual do info deve ser próximo do último close
        if info.get("price") and df is not None:
            df = add_all_indicators(df)
            last_close = float(df["Close"].iloc[-1])
            diff_pct = abs(info["price"] - last_close) / last_close * 100
            # Diferença deve ser menor que 5% (dados podem não ser do mesmo instante)
            assert diff_pct < 5.0 or info["price"] is None
