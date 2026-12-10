"""Módulo 1 — Geração de Queries SQL.

Complete cada função para que ela **retorne uma string SQL** (dialeto SQLite).
As tabelas disponíveis são:

- ``wines``   → colunas: name, region, variety, rating, notes
- ``regions`` → colunas: id, region_name, country, climate, avg_temperature, soil_type

Dica: use o GitHub Copilot Chat (inline, Cmd/Ctrl+I) ou escreva um comentário
descrevendo a query e deixe o Copilot sugerir o SQL. Sempre revise o resultado.

Valide com:  ``python lab/check.py --module sql``
"""
from __future__ import annotations


def avg_rating_by_variety() -> str:
    """Média de ``rating`` por ``variety``, com a contagem de vinhos, ordenada da
    maior média para a menor. Retorne colunas como: variety, avg_rating, total."""
    return """
    SELECT
        variety,
        AVG(rating) AS avg_rating,
        COUNT(*)    AS total
    FROM wines
    GROUP BY variety
    ORDER BY avg_rating DESC, variety
    """


def top10_highest_rated() -> str:
    """Os 10 vinhos com maior ``rating``. Retorne as colunas: name, variety, rating."""
    return """
    SELECT
        name,
        variety,
        rating
    FROM wines
    ORDER BY rating DESC, name
    LIMIT 10
    """


def varieties_above_overall_avg() -> str:
    """Variedades cuja média de ``rating`` é MAIOR que a média geral de todos os
    vinhos. Use ``HAVING`` com uma subquery que calcula a média geral."""
    return """
    WITH overall AS (
        SELECT AVG(rating) AS overall_avg_rating
        FROM wines
    )
    SELECT
        w.variety,
        AVG(w.rating) AS avg_rating
    FROM wines AS w
    GROUP BY w.variety
    HAVING AVG(w.rating) > (SELECT overall_avg_rating FROM overall)
    ORDER BY avg_rating DESC, w.variety
    """


def wines_by_region_climate() -> str:
    """Para cada ``climate`` da tabela ``regions``, conte quantos vinhos existem e a
    média de rating. Faça um ``LEFT JOIN`` de ``regions`` com ``wines`` usando
    ``LIKE`` (wines.region é texto livre, ex: "Mendocino, California")."""
    return """
    WITH climate_wines AS (
        SELECT DISTINCT
            r.climate,
            w.rowid  AS wine_id,
            w.rating AS rating
        FROM regions AS r
        LEFT JOIN wines AS w
            ON w.region LIKE '%' || r.region_name || '%'
    )
    SELECT
        climate,
        COUNT(wine_id) AS total_wines,
        AVG(rating)    AS avg_rating
    FROM climate_wines
    GROUP BY climate
    ORDER BY avg_rating DESC, climate
    """
