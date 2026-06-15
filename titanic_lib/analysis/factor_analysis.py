"""
factor_analysis.py — анализ факторов, влияющих на выживаемость пассажиров.

Предоставляет функции для:
    - вычисления матрицы корреляций числовых признаков;
    - визуализации матрицы корреляций в виде тепловой карты;
    - построения сводных таблиц выживаемости по нескольким категориям;
    - анализа зависимости между признаками и фактом выживания.
"""

import matplotlib
matplotlib.use("TkAgg")  # noqa: E402
import matplotlib.pyplot as plt
import matplotlib.figure as mpl_figure
import seaborn as sns
import pandas as pd
import numpy as np
from typing import List, Optional, Dict


def compute_correlation_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Вычисляет матрицу корреляций числовых признаков.

    Кодирует бинарные категориальные столбцы (Sex → 0/1)
    для включения в корреляционный анализ.

    Args:
        df: DataFrame с данными.

    Returns:
        Матрица корреляций Пирсона.
    """
    work = df.copy()
    # Кодируем пол числовым значением для корреляции
    if "Sex" in work.columns:
        work["Sex_num"] = (work["Sex"] == "female").astype(int)

    numeric_cols = work.select_dtypes(include=[np.number]).columns.tolist()
    if not numeric_cols:
        return pd.DataFrame()

    return work[numeric_cols].corr()


def plot_correlation_heatmap(
    df: pd.DataFrame,
    title: Optional[str] = None,
) -> mpl_figure.Figure:
    """Строит тепловую карту матрицы корреляций.

    Args:
        df: DataFrame с данными.
        title: Заголовок графика.

    Returns:
        Объект Figure с тепловой картой.
    """
    corr = compute_correlation_matrix(df)
    if corr.empty:
        fig, ax = plt.subplots()
        ax.text(0.5, 0.5, "Нет числовых данных", ha="center", va="center")
        return fig

    fig, ax = plt.subplots(figsize=(10, 8))
    mask = np.triu(np.ones_like(corr, dtype=bool))  # скрыть верхний треугольник
    sns.heatmap(
        corr,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        center=0,
        linewidths=0.5,
        ax=ax,
        cbar_kws={"shrink": 0.8},
    )
    ax.set_title(title or "Матрица корреляций признаков", fontsize=14)
    fig.tight_layout()
    return fig


def make_survival_crosstab(
    df: pd.DataFrame,
    group_cols: List[str],
) -> Dict[str, pd.DataFrame]:
    """Формирует сводные таблицы выживаемости по нескольким категориям.

    Args:
        df: DataFrame с данными.
        group_cols: Список категориальных столбцов для группировки.

    Returns:
        Словарь {имя_столбца: сводная таблица DataFrame}.
    """
    results: Dict[str, pd.DataFrame] = {}
    for col in group_cols:
        if col not in df.columns or "Survived" not in df.columns:
            continue
        pivot = pd.crosstab(
            df[col],
            df["Survived"],
            margins=True,
            margins_name="Итого",
        )
        pivot.columns = [
            "Погибли" if c == 0 else ("Выжили" if c == 1 else c)
            for c in pivot.columns
        ]
        pivot["Доля выживших (%)"] = np.where(
            pivot["Итого"] > 0,
            (pivot["Выжили"] / pivot["Итого"] * 100).round(2),
            np.nan,
        )
        results[col] = pivot
    return results


def plot_survival_rate_bar(
    df: pd.DataFrame,
    group_col: str,
    title: Optional[str] = None,
) -> mpl_figure.Figure:
    """Строит диаграмму доли выживших по категориям.

    Args:
        df: DataFrame с данными.
        group_col: Категориальный столбец для оси X.
        title: Заголовок графика.

    Returns:
        Объект Figure с диаграммой.
    """
    if "Survived" not in df.columns or group_col not in df.columns:
        raise ValueError("Необходимы столбцы 'Survived' и указанный group_col.")

    rates = (
        df.groupby(group_col)["Survived"]
        .mean()
        .mul(100)
        .round(2)
        .reset_index()
        .rename(columns={"Survived": "Доля выживших (%)"})
    )

    fig, ax = plt.subplots(figsize=(8, 5))
    colors = sns.color_palette("Blues_r", len(rates))
    ax.bar(
        rates[group_col].astype(str),
        rates["Доля выживших (%)"],
        color=colors,
        edgecolor="white",
        alpha=0.9,
    )
    ax.set_xlabel(group_col, fontsize=12)
    ax.set_ylabel("Доля выживших (%)", fontsize=12)
    ax.set_title(title or f"Доля выживших по «{group_col}»", fontsize=14)
    ax.set_ylim(0, 105)
    ax.grid(axis="y", linestyle="--", alpha=0.7)
    for bar in ax.patches:
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 1.5,
            f"{bar.get_height():.1f}%",
            ha="center", va="bottom", fontsize=10,
        )
    fig.tight_layout()
    return fig
