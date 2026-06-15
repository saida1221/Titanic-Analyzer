"""
model_tab.py — вкладка «Модель» графического интерфейса.

Позволяет выбрать алгоритм классификации, задать параметры разбивки,
обучить модель, просмотреть метрики, предсказать выживаемость
для произвольного набора признаков и экспортировать предсказания.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import Optional
import pandas as pd

from titanic_lib.model.classifier import (
    train_model,
    predict_single,
    export_predictions,
    ALGORITHM_LABELS,
)


class ModelTab(ttk.Frame):
    """Вкладка обучения и применения классификаторов выживаемости.

    Attributes:
        df (Optional[pd.DataFrame]): Текущий датасет.
        _trained_model: Обученная модель или None.
    """

    def __init__(self, parent: tk.Widget, style_cfg: dict, **kwargs) -> None:
        """Создаёт вкладку «Модель».

        Args:
            parent: Родительский виджет.
            style_cfg: Словарь настроек стиля.
            **kwargs: Дополнительные аргументы ttk.Frame.
        """
        super().__init__(parent, **kwargs)
        self.df: Optional[pd.DataFrame] = None
        self._style = style_cfg
        self._trained_model = None
        self._build_ui()

    def set_dataframe(self, df: pd.DataFrame) -> None:
        """Устанавливает новый датасет.

        Args:
            df: Новый DataFrame.
        """
        self.df = df

    def _build_ui(self) -> None:
        """Строит интерфейс вкладки."""
        # Левая панель настроек обучения
        left = ttk.Frame(self, width=280)
        left.pack(side="left", fill="y", padx=10, pady=10)
        left.pack_propagate(False)

        ttk.Label(left, text="Алгоритм классификации:").pack(anchor="w")
        self._algo_var = tk.StringVar(value="random_forest")
        for key, label in ALGORITHM_LABELS.items():
            ttk.Radiobutton(
                left, text=label, variable=self._algo_var, value=key
            ).pack(anchor="w")

        ttk.Separator(left, orient="horizontal").pack(fill="x", pady=6)

        # Размер тестовой выборки
        ttk.Label(left, text="Доля тестовой выборки (0.1–0.5):").pack(anchor="w")
        self._test_size = tk.StringVar(value="0.2")
        ttk.Entry(left, textvariable=self._test_size, width=8).pack(
            anchor="w", pady=(0, 6)
        )

        ttk.Separator(left, orient="horizontal").pack(fill="x", pady=6)

        ttk.Button(left, text="Обучить модель", command=self._train).pack(
            fill="x", pady=3
        )
        ttk.Button(
            left, text="Экспорт предсказаний (CSV)", command=self._export
        ).pack(fill="x", pady=3)

        ttk.Separator(left, orient="horizontal").pack(fill="x", pady=8)

        # Форма ручного предсказания
        ttk.Label(left, text="Предсказание для пассажира:", font=("TkDefaultFont", 10, "bold")).pack(anchor="w")

        fields = [
            ("Pclass (1/2/3):", "pclass", "3"),
            ("Sex (male/female):", "sex", "male"),
            ("Age:", "age", "30"),
            ("SibSp:", "sibsp", "0"),
            ("Parch:", "parch", "0"),
            ("Fare:", "fare", "7.5"),
            ("Embarked (S/C/Q):", "embarked", "S"),
        ]
        self._field_vars = {}
        for label, key, default in fields:
            ttk.Label(left, text=label).pack(anchor="w")
            var = tk.StringVar(value=default)
            self._field_vars[key] = var
            ttk.Entry(left, textvariable=var, width=15).pack(anchor="w", pady=(0, 4))

        ttk.Button(left, text="Предсказать", command=self._predict_single).pack(
            fill="x", pady=3
        )

        # Правая область результатов
        right = ttk.LabelFrame(self, text="Результаты")
        right.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=10)

        sb = ttk.Scrollbar(right, orient="vertical")
        self._result_text = tk.Text(
            right,
            wrap="word",
            state="disabled",
            font=("Courier", 11),
            yscrollcommand=sb.set,
        )
        sb.config(command=self._result_text.yview)
        sb.pack(side="right", fill="y")
        self._result_text.pack(fill="both", expand=True)

    def _append_result(self, text: str) -> None:
        """Добавляет текст в поле результатов.

        Args:
            text: Строка для вывода.
        """
        self._result_text.config(state="normal")
        self._result_text.insert("end", text + "\n")
        self._result_text.see("end")
        self._result_text.config(state="disabled")

    def _clear_result(self) -> None:
        """Очищает поле результатов."""
        self._result_text.config(state="normal")
        self._result_text.delete("1.0", "end")
        self._result_text.config(state="disabled")

    def _train(self) -> None:
        """Обучает выбранный классификатор и выводит метрики качества."""
        if self.df is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите данные.")
            return

        try:
            test_size = float(self._test_size.get())
            if not 0.1 <= test_size <= 0.5:
                raise ValueError("Доля тестовой выборки должна быть от 0.1 до 0.5.")
        except ValueError as exc:
            messagebox.showerror("Ошибка параметра", str(exc))
            return

        algo = self._algo_var.get()
        self._clear_result()
        self._append_result(f"Обучение модели: {ALGORITHM_LABELS.get(algo, algo)}")
        self._append_result(f"Тестовая выборка: {int(test_size * 100)}%")
        self._append_result("-" * 40)

        try:
            model, metrics, X_test, y_test = train_model(
                self.df, algorithm=algo, test_size=test_size
            )
        except Exception as exc:
            messagebox.showerror("Ошибка обучения", str(exc))
            return

        self._trained_model = model

        self._append_result("Метрики качества на тестовой выборке:")
        self._append_result(f"  Accuracy  : {metrics['accuracy']:.4f}")
        self._append_result(f"  Precision : {metrics['precision']:.4f}")
        self._append_result(f"  Recall    : {metrics['recall']:.4f}")
        self._append_result(f"  F1-score  : {metrics['f1']:.4f}")
        self._append_result("-" * 40)
        self._append_result("Модель обучена. Можно использовать предсказание.")

    def _predict_single(self) -> None:
        """Выполняет предсказание для одного пассажира по заданным признакам."""
        if self._trained_model is None:
            messagebox.showwarning("Предупреждение", "Сначала обучите модель.")
            return
        try:
            pclass = int(self._field_vars["pclass"].get())
            sex = self._field_vars["sex"].get().strip()
            age = float(self._field_vars["age"].get())
            sibsp = int(self._field_vars["sibsp"].get())
            parch = int(self._field_vars["parch"].get())
            fare = float(self._field_vars["fare"].get())
            embarked = self._field_vars["embarked"].get().strip()
        except ValueError as exc:
            messagebox.showerror("Ошибка ввода", f"Проверьте введённые данные:\n{exc}")
            return

        result = predict_single(
            self._trained_model, pclass, sex, age, sibsp, parch, fare, embarked
        )
        label = "ВЫЖИЛ" if result["prediction"] == 1 else "ПОГИБ"
        pct = f"{result['probability'] * 100:.1f}%"
        self._append_result(
            f"\nПредсказание: {label} (вероятность выживания: {pct})"
        )

    def _export(self) -> None:
        """Экспортирует предсказания модели для всего датасета в CSV."""
        if self._trained_model is None:
            messagebox.showwarning("Предупреждение", "Сначала обучите модель.")
            return
        if self.df is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите данные.")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV файл", "*.csv")],
            initialfile="predictions.csv",
        )
        if path:
            try:
                export_predictions(self._trained_model, self.df, path)
                messagebox.showinfo("Готово", f"Предсказания сохранены:\n{path}")
            except Exception as exc:
                messagebox.showerror("Ошибка экспорта", str(exc))
