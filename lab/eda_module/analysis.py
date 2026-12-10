"""Módulo 3 — Análise Exploratória de Dados (EDA).

Complete cada função com o apoio do GitHub Copilot. Use ``/explain`` para
entender fórmulas (como o IQR) antes de confiar no código gerado.

Valide com:  ``python lab/check.py --module eda``
"""
from __future__ import annotations

import pandas as pd


def descriptive_stats(df: pd.DataFrame) -> pd.Series:
    """Retorne as estatísticas descritivas da coluna ``rating`` (count, mean,
    std, min, quartis, max). Dica: ``df['rating'].describe()``."""
    return df["rating"].describe()


def detect_outliers_iqr(df: pd.DataFrame, column: str = "rating") -> pd.DataFrame:
    """Retorne as linhas consideradas outliers em ``column`` pelo método IQR
    (valores abaixo de Q1 - 1.5*IQR ou acima de Q3 + 1.5*IQR)."""
    q1 = df[column].quantile(0.25)
    q3 = df[column].quantile(0.75)
    iqr = q3 - q1
    limite_inferior = q1 - 1.5 * iqr
    limite_superior = q3 + 1.5 * iqr
    mascara = (df[column] < limite_inferior) | (df[column] > limite_superior)
    return df[mascara].copy()


def missing_values_report(df: pd.DataFrame) -> pd.Series:
    """Retorne a contagem de valores ausentes por coluna. Dica: ``df.isna().sum()``."""
    return df.isna().sum()


def rating_stats_by_variety(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupe por ``variety`` e retorne count, mean, min e max de ``rating``,
    ordenado pela média decrescente."""
    stats = (
        df.groupby("variety")["rating"]
        .agg(["count", "mean", "min", "max"])
        .reset_index()
    )
    return stats.sort_values(["mean", "variety"], ascending=[False, True])
