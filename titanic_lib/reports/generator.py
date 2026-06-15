import os
import pandas as pd
import numpy as np
from typing import Optional, List


def make_filtered_table(
    df: pd.DataFrame,
    columns: Optional[List[str]] = None,
) -> str:
    """Формирует текстовое представление таблицы выбранных столбцов.

    Args:
        df: DataFrame (уже отфильтрованный при необходимости).
        columns: Список столбцов для включения. Если None — все столбцы.

    Returns:
        Строка с текстовой таблицей.
    """
    if columns:
        existing = [c for c in columns if c in df.columns]
        data = df[existing] if existing else df
    else:
        data = df

    header = f"Таблица данных ({len(data)} строк, {len(data.columns)} столбцов)\n"
    header += "=" * 60 + "\n"
    return header + data.to_string(index=False)


def make_descriptive_stats(
    df: pd.DataFrame,
    columns: Optional[List[str]] = None,
) -> str:
    """Формирует описательную статистику для числовых признаков.

    Вычисляет min, max, mean, std для каждого указанного числового столбца.

    Args:
        df: DataFrame с данными.
        columns: Список числовых столбцов. Если None — все числовые.

    Returns:
        Строка с таблицей описательной статистики.
    """
    numeric = df.select_dtypes(include=[np.number]).columns.tolist()
    if columns:
        numeric = [c for c in columns if c in numeric]
    if not numeric:
        return "Нет числовых столбцов для анализа."

    stats = df[numeric].agg(["min", "max", "mean", "std"]).round(4)
    header = "Описательная статистика\n" + "=" * 60 + "\n"
    return header + stats.to_string()


def make_survival_pivot(
    df: pd.DataFrame,
    group_col: str = "Pclass",
) -> str:
    """Формирует сводную таблицу выживаемости по указанной категории.

    Показывает количество и долю выживших/погибших по группам.

    Args:
        df: DataFrame с данными (должен содержать столбец Survived).
        group_col: Столбец для группировки (Pclass, Sex, Embarked).

    Returns:
        Строка со сводной таблицей выживаемости.
    """
    if "Survived" not in df.columns or group_col not in df.columns:
        return f"Столбцы 'Survived' и '{group_col}' обязательны."

    pivot = df.groupby(group_col)["Survived"].agg(
        Всего="count",
        Выжило="sum",
    )
    pivot["Погибло"] = pivot["Всего"] - pivot["Выжило"]
    pivot["Доля выживших (%)"] = (
        pivot["Выжило"] / pivot["Всего"] * 100
    ).round(2)

    header = f"Выживаемость по группе «{group_col}»\n" + "=" * 60 + "\n"
    return header + pivot.to_string()


def save_report_txt(text: str, filepath: str) -> None:
    """Сохраняет текстовый отчёт в файл.

    Args:
        text: Содержимое отчёта.
        filepath: Полный путь к выходному файлу (.txt или .csv).

    Raises:
        IOError: Если не удалось записать файл.
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as fh:
        fh.write(text)


def save_report_csv(df: pd.DataFrame, filepath: str) -> None:
    """Сохраняет DataFrame в CSV-файл.

    Args:
        df: DataFrame для сохранения.
        filepath: Полный путь к выходному файлу.
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    df.to_csv(filepath, index=False, encoding="utf-8-sig")
