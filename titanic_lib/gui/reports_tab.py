"""
reports_tab.py — вкладка «Текстовые отчёты» графического интерфейса.

Позволяет выбирать тип отчёта, задавать фильтры и столбцы,
просматривать результат и сохранять в файл.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import Optional
import pandas as pd

from titanic_lib.data.loader import filter_dataframe
from titanic_lib.reports.generator import (
    make_filtered_table,
    make_descriptive_stats,
    make_survival_pivot,
    save_report_txt,
    save_report_csv,
)


class ReportsTab(ttk.Frame):
    """Вкладка формирования и просмотра текстовых отчётов.

    Attributes:
        df (Optional[pd.DataFrame]): Текущий датасет.
    """

    def __init__(self, parent: tk.Widget, style_cfg: dict, **kwargs) -> None:
        """Создаёт вкладку «Текстовые отчёты».

        Args:
            parent: Родительский виджет.
            style_cfg: Словарь настроек стиля из AppConfig.
            **kwargs: Дополнительные аргументы ttk.Frame.
        """
        super().__init__(parent, **kwargs)
        self.df: Optional[pd.DataFrame] = None
        self._style = style_cfg
        self._report_text = ""
        self._build_ui()

    def set_dataframe(self, df: pd.DataFrame) -> None:
        """Устанавливает новый датасет.

        Args:
            df: Новый DataFrame.
        """
        self.df = df

    def _build_ui(self) -> None:
        """Строит интерфейс вкладки."""
        # Левая панель управления
        left = ttk.Frame(self, width=260)
        left.pack(side="left", fill="y", padx=10, pady=10)
        left.pack_propagate(False)

        # Тип отчёта
        ttk.Label(left, text="Тип отчёта:").pack(anchor="w", pady=(0, 2))
        self._report_type = tk.StringVar(value="filtered_table")
        report_options = [
            ("Таблица данных", "filtered_table"),
            ("Описательная статистика", "desc_stats"),
            ("Выживаемость по классу", "survival_pclass"),
            ("Выживаемость по полу", "survival_sex"),
            ("Выживаемость по порту", "survival_embarked"),
        ]
        for label, value in report_options:
            ttk.Radiobutton(
                left, text=label, variable=self._report_type, value=value
            ).pack(anchor="w")

        ttk.Separator(left, orient="horizontal").pack(fill="x", pady=8)

        # Фильтры
        ttk.Label(left, text="Фильтры:").pack(anchor="w", pady=(0, 4))

        ttk.Label(left, text="Класс каюты:").pack(anchor="w")
        self._pclass_vars = {}
        pclass_frame = ttk.Frame(left)
        pclass_frame.pack(anchor="w", pady=(0, 6))
        for cls in [1, 2, 3]:
            var = tk.BooleanVar(value=True)
            self._pclass_vars[cls] = var
            ttk.Checkbutton(pclass_frame, text=str(cls), variable=var).pack(
                side="left"
            )

        ttk.Label(left, text="Пол:").pack(anchor="w")
        sex_frame = ttk.Frame(left)
        sex_frame.pack(anchor="w", pady=(0, 6))
        self._sex_vars = {}
        for sex in ["male", "female"]:
            var = tk.BooleanVar(value=True)
            self._sex_vars[sex] = var
            ttk.Checkbutton(sex_frame, text=sex, variable=var).pack(side="left")

        ttk.Label(left, text="Возраст (от / до):").pack(anchor="w")
        age_frame = ttk.Frame(left)
        age_frame.pack(anchor="w", pady=(0, 6))
        self._age_min = tk.StringVar(value="0")
        self._age_max = tk.StringVar(value="100")
        ttk.Entry(age_frame, textvariable=self._age_min, width=5).pack(side="left")
        ttk.Label(age_frame, text=" – ").pack(side="left")
        ttk.Entry(age_frame, textvariable=self._age_max, width=5).pack(side="left")

        ttk.Separator(left, orient="horizontal").pack(fill="x", pady=8)

        # Кнопки
        ttk.Button(left, text="Сформировать отчёт", command=self._generate).pack(
            fill="x", pady=3
        )
        ttk.Button(left, text="Сохранить отчёт (TXT)", command=self._save_txt).pack(
            fill="x", pady=3
        )
        ttk.Button(left, text="Сохранить отчёт (CSV)", command=self._save_csv).pack(
            fill="x", pady=3
        )

        # Правая панель с результатом
        right = ttk.LabelFrame(self, text="Результат")
        right.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=10)

        sb_y = ttk.Scrollbar(right, orient="vertical")
        sb_x = ttk.Scrollbar(right, orient="horizontal")
        self._result_text = tk.Text(
            right,
            wrap="none",
            state="disabled",
            font=("Courier", 10),
            xscrollcommand=sb_x.set,
            yscrollcommand=sb_y.set,
        )
        sb_y.config(command=self._result_text.yview)
        sb_x.config(command=self._result_text.xview)
        sb_y.pack(side="right", fill="y")
        sb_x.pack(side="bottom", fill="x")
        self._result_text.pack(fill="both", expand=True)

    def _get_filter_params(self) -> dict:
        """Считывает параметры фильтрации из виджетов.

        Returns:
            Словарь с параметрами для filter_dataframe().
        """
        pclass = [k for k, v in self._pclass_vars.items() if v.get()]
        sex = [k for k, v in self._sex_vars.items() if v.get()]
        try:
            age_min = float(self._age_min.get())
            age_max = float(self._age_max.get())
        except ValueError:
            age_min, age_max = 0.0, 100.0
        return {
            "pclass": pclass if pclass else None,
            "sex": sex if sex else None,
            "age_range": (age_min, age_max),
        }

    def _generate(self) -> None:
        """Генерирует выбранный тип отчёта и выводит в текстовое поле."""
        if self.df is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите данные.")
            return

        params = self._get_filter_params()
        filtered = filter_dataframe(self.df, **params)
        rtype = self._report_type.get()

        if rtype == "filtered_table":
            text = make_filtered_table(filtered)
        elif rtype == "desc_stats":
            text = make_descriptive_stats(filtered)
        elif rtype == "survival_pclass":
            text = make_survival_pivot(filtered, "Pclass")
        elif rtype == "survival_sex":
            text = make_survival_pivot(filtered, "Sex")
        elif rtype == "survival_embarked":
            text = make_survival_pivot(filtered, "Embarked")
        else:
            text = "Неизвестный тип отчёта."

        self._report_text = text
        self._result_text.config(state="normal")
        self._result_text.delete("1.0", "end")
        self._result_text.insert("end", text)
        self._result_text.config(state="disabled")

    def _save_txt(self) -> None:
        """Сохраняет текущий отчёт в TXT-файл."""
        if not self._report_text:
            messagebox.showwarning("Предупреждение", "Сначала сформируйте отчёт.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Текстовый файл", "*.txt")],
            initialfile="report.txt",
        )
        if path:
            save_report_txt(self._report_text, path)
            messagebox.showinfo("Готово", f"Отчёт сохранён:\n{path}")

    def _save_csv(self) -> None:
        """Сохраняет отфильтрованные данные в CSV-файл."""
        if self.df is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите данные.")
            return
        params = self._get_filter_params()
        filtered = filter_dataframe(self.df, **params)
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV файл", "*.csv")],
            initialfile="report.csv",
        )
        if path:
            save_report_csv(filtered, path)
            messagebox.showinfo("Готово", f"CSV сохранён:\n{path}")
