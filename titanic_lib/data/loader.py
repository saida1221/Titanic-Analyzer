"""
loader.py — загрузка датасета и получение базовой информации о данных.

Предоставляет функции для чтения CSV-файла, получения сводной
информации о структуре датасета, а также первичной проверки данных.
"""

import pandas as pd
import numpy as np
from typing import Optional, Tuple, Dict, Any


def load_csv(filepath: str, encoding: str = "utf-8") -> pd.DataFrame:
    """Загружает CSV-файл и возвращает DataFrame.

    Args:
        filepath: Путь к CSV-файлу.
        encoding: Кодировка файла (по умолчанию utf-8).

    Returns:
        DataFrame с данными из файла.

    Raises:
        FileNotFoundError: Если файл не найден.
        ValueError: Если файл не является корректным CSV.
    """
    try:
        df = pd.read_csv(filepath, encoding=encoding)
    except UnicodeDecodeError:
        # Повторная попытка с latin-1 при ошибке кодировки
        df = pd.read_csv(filepath, encoding="latin-1")
    if df.empty:
        raise ValueError(f"Файл {filepath} не содержит данных.")
    return df


def get_dataset_info(df: pd.DataFrame) -> Dict[str, Any]:
    """Возвращает словарь с основной информацией о датасете.

    Включает количество строк/столбцов, имена и типы признаков,
    количество пропущенных значений по каждому столбцу.

    Args:
        df: DataFrame с данными.

    Returns:
        Словарь с ключами:
            - rows (int): число строк
            - columns (int): число столбцов
            - column_names (list[str]): список названий столбцов
            - dtypes (dict): тип данных каждого столбца
            - missing (dict): количество пропусков по столбцам
            - missing_pct (dict): доля пропусков по столбцам (%)
    """
    missing = df.isnull().sum().to_dict()
    missing_pct = {col: round(val / len(df) * 100, 2)
                   for col, val in missing.items()}
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": list(df.columns),
        "dtypes": {col: str(df[col].dtype) for col in df.columns},
        "missing": missing,
        "missing_pct": missing_pct,
    }


def get_numeric_stats(df: pd.DataFrame) -> pd.DataFrame:
    """Вычисляет описательную статистику для числовых признаков.

    Args:
        df: DataFrame с данными.

    Returns:
        DataFrame со строками: min, max, mean, std для каждого
        числового столбца.
    """
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not numeric_cols:
        return pd.DataFrame()
    stats = df[numeric_cols].agg(["min", "max", "mean", "std"])
    return stats.round(4)


def filter_dataframe(
    df: pd.DataFrame,
    pclass: Optional[list] = None,
    sex: Optional[list] = None,
    age_range: Optional[Tuple[float, float]] = None,
    embarked: Optional[list] = None,
    survived: Optional[list] = None,
) -> pd.DataFrame:
    """Фильтрует DataFrame по заданным условиям.

    Args:
        df: Исходный DataFrame.
        pclass: Список допустимых классов каюты (1, 2, 3).
        sex: Список допустимых полов ('male', 'female').
        age_range: Кортеж (min_age, max_age) для фильтрации по возрасту.
        embarked: Список кодов портов посадки ('S', 'C', 'Q').
        survived: Список значений признака выживания (0, 1).

    Returns:
        Отфильтрованный DataFrame.
    """
    result = df.copy()

    if pclass:
        result = result[result["Pclass"].isin(pclass)]

    if sex:
        result = result[result["Sex"].isin(sex)]

    if age_range is not None:
        min_age, max_age = age_range
        result = result[
            result["Age"].between(min_age, max_age, inclusive="both")
        ]

    if embarked:
        result = result[result["Embarked"].isin(embarked)]

    if survived is not None and len(survived) > 0:
        result = result[result["Survived"].isin(survived)]

    return result


def get_column_unique_values(df: pd.DataFrame,
                              col: str) -> list:
    """Возвращает список уникальных значений указанного столбца.

    Args:
        df: DataFrame с данными.
        col: Имя столбца.

    Returns:
        Отсортированный список уникальных не-NaN значений.
    """
    return sorted(df[col].dropna().unique().tolist())
