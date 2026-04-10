"""Testes unitários para o módulo src/ml.py."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import pytest
from sklearn.linear_model import LinearRegression

from src.ml import (
    prepare_ml_data,
    train_linear_regression,
    predict_future_days,
    calculate_model_accuracy,
    plot_prediction,
)


@pytest.fixture
def df_tendencia_alta():
    """DataFrame com tendência de alta clara para testes de ML."""
    dates = pd.date_range("2025-01-01", periods=100, freq="B")
    np.random.seed(42)
    # Tendência de alta com ruído
    prices = 100 + np.arange(100) * 0.5 + np.random.randn(100) * 2
    return pd.DataFrame(
        {
            "Date": dates,
            "Close": prices,
        }
    )


@pytest.fixture
def modelo_treinado(df_tendencia_alta):
    """Modelo já treinado para testes."""
    X, y, _ = prepare_ml_data(df_tendencia_alta)
    model = train_linear_regression(X, y)
    return model, df_tendencia_alta


class TestPrepareMlData:
    """Testes para prepare_ml_data()."""

    def test_retorna_3_valores(self, df_tendencia_alta):
        """Deve retornar X, y, df_original."""
        result = prepare_ml_data(df_tendencia_alta)
        assert len(result) == 3

    def test_x_shape_correta(self, df_tendencia_alta):
        """X deve ter shape (n_samples, 1)."""
        X, y, df = prepare_ml_data(df_tendencia_alta)
        assert X.shape == (100, 1)

    def test_y_length(self, df_tendencia_alta):
        """y deve ter mesmo comprimento que o DataFrame."""
        X, y, df = prepare_ml_data(df_tendencia_alta)
        assert len(y) == len(df_tendencia_alta)

    def test_day_column_adicionada(self, df_tendencia_alta):
        """DataFrame retornado deve ter coluna 'Day'."""
        X, y, df = prepare_ml_data(df_tendencia_alta)
        assert "Day" in df.columns

    def test_day_sequencia_correta(self, df_tendencia_alta):
        """Coluna Day deve ser 0, 1, 2, ..., n-1."""
        X, y, df = prepare_ml_data(df_tendencia_alta)
        assert df["Day"].iloc[0] == 0
        assert df["Day"].iloc[-1] == 99


class TestTrainLinearRegression:
    """Testes para train_linear_regression()."""

    def test_retorna_modelo(self, df_tendencia_alta):
        """Deve retornar um LinearRegression treinado."""
        X, y, _ = prepare_ml_data(df_tendencia_alta)
        model = train_linear_regression(X, y)
        assert isinstance(model, LinearRegression)

    def test_modelo_tem_coeficiente(self, df_tendencia_alta):
        """Modelo deve ter coeficiente definido."""
        X, y, _ = prepare_ml_data(df_tendencia_alta)
        model = train_linear_regression(X, y)
        assert model.coef_ is not None
        assert len(model.coef_) == 1


class TestPredictFutureDays:
    """Testes para predict_future_days()."""

    def test_retorna_dataframe(self, modelo_treinado):
        """Deve retornar um DataFrame."""
        model, df = modelo_treinado
        pred_df = predict_future_days(model, df, days=30)
        assert isinstance(pred_df, pd.DataFrame)

    def test_numero_de_dias(self, modelo_treinado):
        """Deve retornar exatamente 'days' linhas."""
        model, df = modelo_treinado
        pred_df = predict_future_days(model, df, days=30)
        assert len(pred_df) == 30

    def test_colunas_esperadas(self, modelo_treinado):
        """Deve ter colunas 'Data' e 'Previsão'."""
        model, df = modelo_treinado
        pred_df = predict_future_days(model, df, days=30)
        assert "Data" in pred_df.columns
        assert "Previsão" in pred_df.columns

    def test_previsoes_sao_numericas(self, modelo_treinado):
        """Previsões devem ser numéricas."""
        model, df = modelo_treinado
        pred_df = predict_future_days(model, df, days=30)
        assert np.isfinite(pred_df["Previsão"]).all()

    def test_datas_futuras(self, modelo_treinado):
        """Datas devem ser posteriores à última data do DataFrame."""
        model, df = modelo_treinado
        pred_df = predict_future_days(model, df, days=30)
        last_date = df["Date"].iloc[-1]
        assert (pred_df["Data"] > last_date).all()


class TestCalculateModelAccuracy:
    """Testes para calculate_model_accuracy()."""

    def test_retorna_float(self, modelo_treinado):
        """Deve retornar um float (R² score)."""
        model, df = modelo_treinado
        X, y, _ = prepare_ml_data(df)
        r2 = calculate_model_accuracy(model, X, y)
        assert isinstance(r2, float)

    def test_r2_entre_0_e_1(self, modelo_treinado):
        """R² deve estar entre 0 e 1 para um modelo razoável."""
        model, df = modelo_treinado
        X, y, _ = prepare_ml_data(df)
        r2 = calculate_model_accuracy(model, X, y)
        assert 0 <= r2 <= 1

    def test_r2_alto_para_tendencia_clara(self, df_tendencia_alta):
        """R² deve ser alto para dados com tendência clara."""
        X, y, _ = prepare_ml_data(df_tendencia_alta)
        model = train_linear_regression(X, y)
        r2 = calculate_model_accuracy(model, X, y)
        assert r2 > 0.5  # Tendência clara = R² alto


class TestPlotPrediction:
    """Testes para plot_prediction()."""

    def test_retorna_figure(self, modelo_treinado):
        """Deve retornar um go.Figure."""
        model, df = modelo_treinado
        X, y, df_ml = prepare_ml_data(df)
        pred_df = predict_future_days(model, df_ml, days=30)
        fig = plot_prediction(df_ml, pred_df)
        assert isinstance(fig, go.Figure)

    def test_tem_2_traces(self, modelo_treinado):
        """Deve ter 2 traces: histórico + previsão (shape/annotation não contam)."""
        model, df = modelo_treinado
        X, y, df_ml = prepare_ml_data(df)
        pred_df = predict_future_days(model, df_ml, days=30)
        fig = plot_prediction(df_ml, pred_df)
        assert len(fig.data) == 2  # histórico + previsão
        assert len(fig.layout.shapes) == 1  # linha vertical

    def test_titulo_contem_previsao(self, modelo_treinado):
        """Título deve mencionar previsão."""
        model, df = modelo_treinado
        X, y, df_ml = prepare_ml_data(df)
        pred_df = predict_future_days(model, df_ml, days=30)
        fig = plot_prediction(df_ml, pred_df)
        assert "Previsão" in fig.layout.title.text
