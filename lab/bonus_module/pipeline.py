"""Pipeline ETL do bônus: lê, limpa, valida e exporta o resumo por variedade.

Execute a partir da raiz do repositório:  ``python -m lab.bonus_module.pipeline``
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from lab.eda_module.analysis import missing_values_report, rating_stats_by_variety
from lab.pandas_module.transformations import clean_ratings, load_wines

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "lab" / "data" / "train_sample.csv"
OUTPUT_DIR = ROOT / "lab" / "outputs" / "bonus"
REQUIRED_COLUMNS = ["name", "region", "variety", "rating", "notes"]
UNKNOWN_VARIETY = "Unknown"


class PipelineError(Exception):
    """Falha esperada do pipeline, com mensagem voltada ao usuário."""


def validate_input_file(path: Path) -> None:
    if not path.is_file():
        raise PipelineError(f"Arquivo de entrada não encontrado: {path}")


def read_input(path: Path) -> pd.DataFrame:
    try:
        df = load_wines(str(path))
    except pd.errors.EmptyDataError as exc:
        raise PipelineError(f"Arquivo de entrada está vazio: {path}") from exc

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise PipelineError(f"Colunas obrigatórias ausentes: {', '.join(missing)}")
    if df.empty:
        raise PipelineError(f"Arquivo de entrada não contém registros: {path}")
    return df


def prepare_variety(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Preenche variedades nulas ou em branco com ``Unknown`` em uma cópia."""
    result = df.copy()
    variety = result["variety"].fillna("").astype(str).str.strip()
    blank = variety.eq("")
    result["variety"] = variety.mask(blank, UNKNOWN_VARIETY)
    return result, int(blank.sum())


def validate_transformed(df: pd.DataFrame) -> None:
    if df.empty:
        raise PipelineError("Nenhum registro válido restou após a limpeza.")
    if not pd.api.types.is_numeric_dtype(df["rating"]):
        raise PipelineError("A coluna rating não é numérica após a limpeza.")
    if df["rating"].isna().any():
        raise PipelineError("Há ratings nulos após a limpeza.")
    if not np.isfinite(df["rating"].to_numpy()).all():
        raise PipelineError("Há ratings infinitos após a limpeza.")
    if df["variety"].isna().any() or df["variety"].str.strip().eq("").any():
        raise PipelineError("Há variedades nulas ou em branco após o preenchimento.")


def build_summary(df: pd.DataFrame) -> pd.DataFrame:
    stats = rating_stats_by_variety(df)
    return (
        stats.rename(columns={"count": "wine_count", "mean": "avg_rating"})
        [["variety", "wine_count", "avg_rating"]]
        .sort_values(["wine_count", "variety"], ascending=[False, True])
        .reset_index(drop=True)
    )


def validate_summary(summary: pd.DataFrame, df: pd.DataFrame) -> None:
    if int(summary["wine_count"].sum()) != len(df):
        raise PipelineError("A soma de wine_count não confere com as linhas limpas.")
    if summary["variety"].duplicated().any():
        raise PipelineError("Há variedades repetidas no resumo.")
    if not np.isfinite(summary["avg_rating"].to_numpy()).all():
        raise PipelineError("Há médias de rating não finitas no resumo.")


def escape_markdown_cell(value: str) -> str:
    """Escapa barras e pipes e remove quebras de linha para não quebrar a célula."""
    text = value.replace("\\", "\\\\").replace("|", "\\|")
    return " ".join(text.splitlines())


def markdown_table(summary: pd.DataFrame) -> str:
    lines = ["| Variedade | Vinhos | Média de rating |", "|---|---:|---:|"]
    for row in summary.itertuples(index=False):
        variety = escape_markdown_cell(str(row.variety))
        lines.append(f"| {variety} | {row.wine_count} | {row.avg_rating:.2f} |")
    return "\n".join(lines)


def remove_stale_outputs() -> None:
    for name in ("summary.csv", "summary.md"):
        (OUTPUT_DIR / name).unlink(missing_ok=True)


def write_outputs(summary: pd.DataFrame, counts: dict[str, int]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    summary.to_csv(OUTPUT_DIR / "summary.csv", index=False, encoding="utf-8")
    report = [
        "# Resumo ETL: vinhos por variedade",
        "",
        f"- Linhas lidas: {counts['lidas']}",
        f"- Ratings removidos: {counts['ratings_removidos']}",
        f"- Variedades preenchidas com {UNKNOWN_VARIETY}: {counts['unknown']}",
        f"- Linhas após limpeza: {counts['finais']}",
        "",
        markdown_table(summary),
    ]
    (OUTPUT_DIR / "summary.md").write_text("\n".join(report) + "\n", encoding="utf-8")


def run(input_path: Path) -> None:
    validate_input_file(input_path)
    remove_stale_outputs()

    raw = read_input(input_path)
    print(f"Linhas lidas: {len(raw)}")
    print("Nulos antes da limpeza:")
    print(missing_values_report(raw).to_string())

    cleaned = clean_ratings(raw)
    ratings_removed = len(raw) - len(cleaned)
    final, unknown_count = prepare_variety(cleaned)
    validate_transformed(final)

    summary = build_summary(final)
    validate_summary(summary, final)

    print(f"Ratings removidos: {ratings_removed}")
    print(f"Variedades preenchidas com {UNKNOWN_VARIETY}: {unknown_count}")
    print(f"Linhas após limpeza: {len(final)}")
    print(f"Grupos no resumo: {len(summary)}")

    write_outputs(
        summary,
        {
            "lidas": len(raw),
            "ratings_removidos": ratings_removed,
            "unknown": unknown_count,
            "finais": len(final),
        },
    )
    print(f"Arquivos gerados em: {OUTPUT_DIR}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ETL do bônus: resumo de vinhos por variedade.")
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help="CSV de entrada (padrão: lab/data/train_sample.csv)",
    )
    args = parser.parse_args(argv)
    try:
        run(args.input)
    except PipelineError as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
