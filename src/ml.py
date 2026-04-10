"""Módulo de modelos de Machine Learning para previsão."""

from __future__ import annotations

from datetime import timedelta

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
import plotly.graph_objects as go


def prepare_ml_data(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, pd.DataFrame]:
    """Prepara dados para treinamento de modelo de previsão.

    Cria uma coluna 'Day' como sequência numérica (0, 1, 2, ...)
    para usar como feature no modelo de regressão.

    Args:
        df: DataFrame com coluna 'Close' e 'Date'.

    Returns:
        tuple: (X, y, df_original)
            - X: Array 2D com feature 'Day'
            - y: Array 1D com preços de fechamento
            - df_original: DataFrame original (cópia)
    """
    df = df.copy()
    df["Day"] = np.arange(len(df))

    X = df[["Day"]].values
    y = df["Close"].values

    return X, y, df


def train_linear_regression(X: np.ndarray, y: np.ndarray) -> LinearRegression:
    """Treina um modelo de Regressão Linear.

    Args:
        X: Features de treino (array 2D).
        y: Target de treino (array 1D).

    Returns:
        LinearRegression: Modelo treinado.
    """
    model = LinearRegression()
    model.fit(X, y)
    return model


def predict_future_days(
    model: LinearRegression, df: pd.DataFrame, days: int = 30
) -> pd.DataFrame:
    """Gera previsão de preço para os próximos dias.

    Args:
        model: Modelo treinado de Regressão Linear.
        df: DataFrame original (usa o último 'Day' como base).
        days: Número de dias para prever (default 30).

    Returns:
        pd.DataFrame: DataFrame com colunas 'Data' e 'Previsão'.
    """
    last_day = len(df) - 1
    future_days = np.arange(last_day + 1, last_day + 1 + days).reshape(-1, 1)

    predictions = model.predict(future_days)

    last_date = df["Date"].iloc[-1]
    future_dates = pd.date_range(
        start=last_date + timedelta(days=1),
        periods=days,
        freq="B",  # Business days
    )

    pred_df = pd.DataFrame(
        {
            "Data": list(future_dates),
            "Previsão": list(predictions),
        }
    )

    return pred_df


def calculate_model_accuracy(
    model: LinearRegression, X: np.ndarray, y: np.ndarray
) -> float:
    """Calcula o R² score do modelo.

    Args:
        model: Modelo treinado.
        X: Features de treino.
        y: Target de treino.

    Returns:
        float: R² score (quanto mais próximo de 1, melhor).
    """
    return model.score(X, y)


def plot_prediction(df: pd.DataFrame, pred_df: pd.DataFrame) -> go.Figure:
    """Cria um gráfico de previsão com histórico + previsão futura.

    Args:
        df: DataFrame original com colunas 'Date' e 'Close'.
        pred_df: DataFrame de previsão com colunas 'Data' e 'Previsão'.

    Returns:
        go.Figure: Figura Plotly com histórico e previsão.
    """
    fig = go.Figure()

    # Histórico
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["Close"],
            name="Histórico",
            line=dict(color="#FAFAFA", width=2),
        )
    )

    # Linha vertical de separação
    last_date = df["Date"].iloc[-1]
    fig.add_shape(
        type="line",
        x0=last_date,
        y0=0,
        x1=last_date,
        y1=1,
        yref="paper",
        line=dict(color="#888", width=1, dash="dot"),
    )
    fig.add_annotation(
        x=last_date,
        y=1,
        yref="paper",
        text="Hoje",
        showarrow=False,
        font=dict(size=10, color="#888"),
        yanchor="bottom",
    )

    # Previsão
    fig.add_trace(
        go.Scatter(
            x=pred_df["Data"],
            y=pred_df["Previsão"],
            name="Previsão IA",
            line=dict(color="#00D4AA", width=2, dash="dash"),
        )
    )

    fig.update_layout(
        title="Previsão com Regressão Linear (próximos 30 dias)",
        xaxis_title="Data",
        yaxis_title="Preço (R$)",
        height=400,
        template="plotly_dark",
        legend=dict(yanchor="top", y=0.99, xanchor="left", x=0.01),
    )

    return fig
