"""
charts.py — построение графических отчётов по датасету Титаника.

Предоставляет функции для создания:
    - гистограммы распределения числового признака;
    - диаграммы рассеяния двух числовых признаков;
    - столбчатой диаграммы выживаемости по категориям;
    - ящика с усами (boxplot) по категориям выживаемости.

Каждая функция возвращает объект Figure для встраивания в GUI
или сохранения на диск.
"""

import os
import matplotlib
matplotlib.use("TkAgg")  # noqa: E402 — должно быть до pyplot
import matplotlib.pyplot as plt
import matplotlib.figure as mpl_figure
import seaborn as sns
import pandas as pd
import numpy as np
from typing import Optional

# Единый стиль для всех графиков
sns.set_theme(style="whitegrid", palette="muted")


def plot_histogram(
    df: pd.DataFrame,
    column: str,
    bins: int = 20,
    title: Optional[str] = None,
) -> mpl_figure.Figure:
    """Строит гистограмму распределения числового признака.

    Args:
        df: DataFrame с данными.
        column: Имя числового столбца.
        bins: Количество интервалов гистограммы.
        title: Заголовок графика (по умолчанию формируется автоматически).

    Returns:
        Объект Figure с гистограммой.
    """
    fig, ax = plt.subplots(figsize=(8, 5))
    data = df[column].dropna()
    ax.hist(data, bins=bins, color="#1565c0", edgecolor="white", alpha=0.85)
    ax.set_xlabel(column, fontsize=12)
    ax.set_ylabel("Количество", fontsize=12)
    ax.set_title(title or f"Распределение признака «{column}»", fontsize=14)
    ax.grid(axis="y", linestyle="--", alpha=0.7)
    fig.tight_layout()
    return fig


def plot_scatter(
    df: pd.DataFrame,
    x_col: str,
    y_col: str,
    hue_col: Optional[str] = "Survived",
    title: Optional[str] = None,
) -> mpl_figure.Figure:
    """Строит диаграмму рассеяния для двух числовых признаков.

    Args:
        df: DataFrame с данными.
        x_col: Имя столбца для оси X.
        y_col: Имя столбца для оси Y.
        hue_col: Столбец для цветовой раскраски точек.
        title: Заголовок графика.

    Returns:
        Объект Figure с диаграммой рассеяния.
    """
    fig, ax = plt.subplots(figsize=(8, 5))
    data = df[[x_col, y_col, hue_col]].dropna() if hue_col else df[[x_col, y_col]].dropna()

    if hue_col and hue_col in data.columns:
        palette = {0: "#e53935", 1: "#43a047"}
        for val, grp in data.groupby(hue_col):
            label = "Выжил" if val == 1 else "Погиб"
            ax.scatter(
                grp[x_col], grp[y_col],
                label=label,
                color=palette.get(val, "#888"),
                alpha=0.65, s=30,
            )
        ax.legend(title=hue_col, fontsize=10)
    else:
        ax.scatter(data[x_col], data[y_col], alpha=0.65, s=30, color="#1565c0")

    ax.set_xlabel(x_col, fontsize=12)
    ax.set_ylabel(y_col, fontsize=12)
    ax.set_title(title or f"«{x_col}» vs «{y_col}»", fontsize=14)
    ax.grid(linestyle="--", alpha=0.5)
    fig.tight_layout()
    return fig


def plot_survival_bar(
    df: pd.DataFrame,
    group_col: str = "Pclass",
    title: Optional[str] = None,
) -> mpl_figure.Figure:
    """Строит столбчатую диаграмму выживаемости по категории.

    Args:
        df: DataFrame с данными.
        group_col: Столбец для группировки (Pclass, Sex, Embarked).
        title: Заголовок графика.

    Returns:
        Объект Figure со столбчатой диаграммой.
    """
    if "Survived" not in df.columns or group_col not in df.columns:
        raise ValueError(
            f"Столбцы 'Survived' и '{group_col}' обязательны для построения графика."
        )

    pivot = df.groupby([group_col, "Survived"]).size().unstack(fill_value=0)
    pivot.columns = ["Погибли" if c == 0 else "Выжили" for c in pivot.columns]

    fig, ax = plt.subplots(figsize=(8, 5))
    pivot.plot(
        kind="bar",
        ax=ax,
        color=["#e53935", "#43a047"],
        edgecolor="white",
        alpha=0.9,
    )
    ax.set_xlabel(group_col, fontsize=12)
    ax.set_ylabel("Количество пассажиров", fontsize=12)
    ax.set_title(title or f"Выживаемость по группе «{group_col}»", fontsize=14)
    ax.legend(fontsize=10)
    ax.grid(axis="y", linestyle="--", alpha=0.7)
    plt.xticks(rotation=0)
    fig.tight_layout()
    return fig


def plot_boxplot(
    df: pd.DataFrame,
    value_col: str,
    group_col: str = "Survived",
    title: Optional[str] = None,
) -> mpl_figure.Figure:
    """Строит boxplot числового признака по категориям выживаемости.

    Args:
        df: DataFrame с данными.
        value_col: Числовой столбец (Age, Fare и т.д.).
        group_col: Категориальный столбец для разбивки (Survived, Pclass и др.).
        title: Заголовок графика.

    Returns:
        Объект Figure с boxplot.
    """
    data = df[[value_col, group_col]].dropna()
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.boxplot(
        data=data,
        x=group_col,
        y=value_col,
        palette="Blues",
        ax=ax,
        linewidth=1.2,
    )
    ax.set_xlabel(group_col, fontsize=12)
    ax.set_ylabel(value_col, fontsize=12)
    ax.set_title(title or f"«{value_col}» по группам «{group_col}»", fontsize=14)
    ax.grid(axis="y", linestyle="--", alpha=0.7)
    fig.tight_layout()
    return fig


def save_figure(fig: mpl_figure.Figure, filepath: str, dpi: int = 150) -> None:
    """Сохраняет Figure в PNG-файл.

    Args:
        fig: Объект Figure для сохранения.
        filepath: Полный путь к выходному файлу.
        dpi: Разрешение изображения (точек на дюйм).
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    fig.savefig(filepath, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
