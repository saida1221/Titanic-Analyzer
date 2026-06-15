"""
classifier.py — обучение, оценка и применение классификаторов выживаемости.

Поддерживаемые алгоритмы:
    - Дерево решений (DecisionTreeClassifier)
    - Логистическая регрессия (LogisticRegression)
    - Случайный лес (RandomForestClassifier)

Предоставляет функции предобработки данных, обучения модели,
оценки качества и формирования предсказаний.
"""

import os
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple, Optional

from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
)
from sklearn.preprocessing import LabelEncoder

# Признаки, используемые при обучении
FEATURES = ["Pclass", "Sex", "Age", "SibSp", "Parch", "Fare", "Embarked"]
TARGET = "Survived"

# Словарь доступных алгоритмов
ALGORITHMS: Dict[str, Any] = {
    "decision_tree": DecisionTreeClassifier,
    "logistic_regression": LogisticRegression,
    "random_forest": RandomForestClassifier,
}

ALGORITHM_LABELS: Dict[str, str] = {
    "decision_tree": "Дерево решений",
    "logistic_regression": "Логистическая регрессия",
    "random_forest": "Случайный лес",
}


def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    """Предобрабатывает датасет для обучения классификатора.

    Выполняет:
        - отбор нужных столбцов;
        - удаление строк с пропусками;
        - кодирование категориальных признаков (Sex, Embarked).

    Args:
        df: Исходный DataFrame.

    Returns:
        Подготовленный DataFrame.
    """
    cols = FEATURES + [TARGET]
    present = [c for c in cols if c in df.columns]
    data = df[present].copy()
    data = data.dropna()

    # Кодирование пола
    if "Sex" in data.columns:
        data["Sex"] = (data["Sex"] == "female").astype(int)

    # Кодирование порта посадки
    if "Embarked" in data.columns:
        le = LabelEncoder()
        data["Embarked"] = le.fit_transform(data["Embarked"].astype(str))

    return data


def train_model(
    df: pd.DataFrame,
    algorithm: str = "random_forest",
    test_size: float = 0.2,
    random_state: int = 42,
    **kwargs: Any,
) -> Tuple[Any, Dict[str, float], pd.DataFrame, pd.DataFrame]:
    """Обучает классификатор и возвращает модель с метриками.

    Args:
        df: Предобработанный DataFrame.
        algorithm: Ключ алгоритма из ALGORITHMS.
        test_size: Доля тестовой выборки (0.0–1.0).
        random_state: Зерно генератора случайных чисел.
        **kwargs: Дополнительные гиперпараметры классификатора.

    Returns:
        Кортеж (модель, метрики, X_test, y_test).
            метрики содержат: accuracy, precision, recall, f1.

    Raises:
        ValueError: Если указан неизвестный алгоритм.
    """
    if algorithm not in ALGORITHMS:
        raise ValueError(
            f"Неизвестный алгоритм '{algorithm}'. "
            f"Доступны: {list(ALGORITHMS.keys())}"
        )

    data = preprocess(df)
    feature_cols = [c for c in FEATURES if c in data.columns]
    X = data[feature_cols]
    y = data[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    clf_class = ALGORITHMS[algorithm]
    if algorithm == "logistic_regression":
        clf = clf_class(max_iter=1000, random_state=random_state, **kwargs)
    elif algorithm in ("decision_tree", "random_forest"):
        clf = clf_class(random_state=random_state, **kwargs)
    else:
        clf = clf_class(**kwargs)

    clf.fit(X_train, y_train)
    y_pred = clf.predict(X_test)

    metrics = {
        "accuracy": round(accuracy_score(y_test, y_pred), 4),
        "precision": round(precision_score(y_test, y_pred, zero_division=0), 4),
        "recall": round(recall_score(y_test, y_pred, zero_division=0), 4),
        "f1": round(f1_score(y_test, y_pred, zero_division=0), 4),
    }

    return clf, metrics, X_test, y_test


def predict_single(
    model: Any,
    pclass: int,
    sex: str,
    age: float,
    sibsp: int,
    parch: int,
    fare: float,
    embarked: str,
) -> Dict[str, Any]:
    """Предсказывает выживаемость для одного пассажира.

    Args:
        model: Обученная модель классификатора.
        pclass: Класс каюты (1, 2, 3).
        sex: Пол ('male' или 'female').
        age: Возраст пассажира.
        sibsp: Количество братьев/сестёр и супругов на борту.
        parch: Количество родителей/детей на борту.
        fare: Стоимость билета.
        embarked: Порт посадки ('S', 'C', 'Q').

    Returns:
        Словарь с ключами 'prediction' (0/1) и 'probability' (вероятность).
    """
    sex_enc = 1 if sex.lower() == "female" else 0
    embarked_map = {"C": 0, "Q": 1, "S": 2}
    embarked_enc = embarked_map.get(embarked.upper(), 2)

    row = pd.DataFrame(
        [[pclass, sex_enc, age, sibsp, parch, fare, embarked_enc]],
        columns=FEATURES,
    )
    prediction = int(model.predict(row)[0])
    if hasattr(model, "predict_proba"):
        probability = float(model.predict_proba(row)[0][1])
    else:
        probability = float(prediction)

    return {"prediction": prediction, "probability": round(probability, 4)}


def export_predictions(
    model: Any,
    df: pd.DataFrame,
    filepath: str,
) -> pd.DataFrame:
    """Экспортирует предсказания модели для всего датасета в CSV.

    Args:
        model: Обученная модель.
        df: DataFrame с исходными данными.
        filepath: Путь для сохранения файла.

    Returns:
        DataFrame с предсказаниями.
    """
    data = preprocess(df)
    feature_cols = [c for c in FEATURES if c in data.columns]
    X = data[feature_cols]
    predictions = model.predict(X)

    result = data.copy()
    result["Predicted_Survived"] = predictions

    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    result.to_csv(filepath, index=False, encoding="utf-8-sig")
    return result
