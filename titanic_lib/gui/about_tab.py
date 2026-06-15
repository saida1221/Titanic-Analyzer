"""
about_tab.py — вкладка «Справка / О программе» графического интерфейса.

Отображает информацию о приложении, датасете и авторах.
"""

import tkinter as tk
from tkinter import ttk


ABOUT_TEXT = """
Titanic Analyzer
================

Назначение приложения
---------------------
Приложение предназначено для загрузки, анализа и визуализации
датасета о пассажирах парохода Титаник.

Основные возможности:
  • Загрузка и предпросмотр CSV-датасета
  • Фильтрация данных по классу, полу, возрасту и порту посадки
  • Текстовые отчёты (таблицы, статистика, сводки выживаемости)
  • Графические отчёты (гистограммы, scatter, bar, boxplot)
  • Факторный анализ выживаемости (матрица корреляций, сводные таблицы)
  • Обучение классификаторов (дерево решений, логистическая регрессия,
    случайный лес) с оценкой качества (accuracy, precision, recall, F1)
  • Предсказание выживаемости для произвольного пассажира
  • Экспорт отчётов (TXT, CSV) и графиков (PNG)
  • Настройка интерфейса через INI-файл

О датасете
----------
Titanic Dataset содержит информацию о пассажирах парохода Титаник,
потерпевшего крушение 15 апреля 1912 года.

Основные поля датасета:
  PassengerId — уникальный идентификатор пассажира
  Survived    — факт выживания (1 — выжил, 0 — погиб)
  Pclass      — класс каюты (1, 2, 3)
  Name        — имя пассажира
  Sex         — пол пассажира
  Age         — возраст пассажира
  SibSp       — число братьев/сестёр и супругов на борту
  Parch       — число родителей/детей на борту
  Ticket      — номер билета
  Fare        — стоимость билета
  Cabin       — номер каюты
  Embarked    — порт посадки (C = Cherbourg, Q = Queenstown, S = Southampton)

Источник данных: https://www.kaggle.com/c/titanic/data

О программе
-----------
  Версия  : 1.0.0
  Курс    : Python в науке о данных
  Учебное заведение: НИУ ВШЭ МИЭМ
  Год     : 2026

Авторы
------
  Студенты группы БИВ 257

Технический стек
----------------
  Python 3.10 | pandas | numpy | matplotlib | seaborn | scikit-learn | tkinter
"""


class AboutTab(ttk.Frame):
    """Вкладка «Справка / О программе»."""

    def __init__(self, parent: tk.Widget, **kwargs) -> None:
        """Создаёт вкладку «Справка / О программе».

        Args:
            parent: Родительский виджет.
            **kwargs: Дополнительные аргументы ttk.Frame.
        """
        super().__init__(parent, **kwargs)
        self._build_ui()

    def _build_ui(self) -> None:
        """Строит интерфейс вкладки."""
        sb = ttk.Scrollbar(self, orient="vertical")
        text = tk.Text(
            self,
            wrap="word",
            state="disabled",
            font=("Courier", 11),
            padx=16,
            pady=12,
            yscrollcommand=sb.set,
        )
        sb.config(command=text.yview)
        sb.pack(side="right", fill="y")
        text.pack(fill="both", expand=True)

        text.config(state="normal")
        text.insert("end", ABOUT_TEXT)
        text.config(state="disabled")
