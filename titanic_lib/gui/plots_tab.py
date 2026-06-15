"""
plots_tab.py — вкладка «Графики» графического интерфейса.

Позволяет выбирать тип графика и переменные, строить предпросмотр
внутри приложения и сохранять изображение в PNG.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import Optional
import pandas as pd

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from titanic_lib.plots.charts import (
    plot_histogram,
    plot_scatter,
    plot_survival_bar,
    plot_boxplot,
    save_figure,
)


class PlotsTab(ttk.Frame):
    """Вкладка построения графических отчётов.

    Attributes:
        df (Optional[pd.DataFrame]): Текущий датасет.
    """

    def __init__(self, parent: tk.Widget, style_cfg: dict, **kwargs) -> None:
        """Создаёт вкладку «Графики».

        Args:
            parent: Родительский виджет.
            style_cfg: Словарь настроек стиля.
            **kwargs: Дополнительные аргументы ttk.Frame.
        """
        super().__init__(parent, **kwargs)
        self.df: Optional[pd.DataFrame] = None
        self._style = style_cfg
        self._current_fig = None
        self._canvas_widget = None
        self._build_ui()

    def set_dataframe(self, df: pd.DataFrame) -> None:
        """Устанавливает новый датасет и обновляет доступные столбцы.

        Args:
            df: Новый DataFrame.
        """
        self.df = df
        cols = list(df.columns)
        numeric = df.select_dtypes(include="number").columns.tolist()
        cat_cols = ["Pclass", "Sex", "Embarked", "Survived"]
        cat_cols = [c for c in cat_cols if c in cols]

        for combo in (self._x_combo, self._y_combo, self._val_combo):
            combo["values"] = numeric
        if numeric:
            self._x_combo.set(numeric[0])
            self._y_combo.set(numeric[1] if len(numeric) > 1 else numeric[0])
            self._val_combo.set(numeric[0])

        for combo in (self._group_combo, self._box_group_combo):
            combo["values"] = cat_cols
        if cat_cols:
            self._group_combo.set(cat_cols[0])
            self._box_group_combo.set(cat_cols[0])

    def _build_ui(self) -> None:
        """Строит интерфейс вкладки."""
        # Левая панель управления
        left = ttk.Frame(self, width=240)
        left.pack(side="left", fill="y", padx=10, pady=10)
        left.pack_propagate(False)

        ttk.Label(left, text="Тип графика:").pack(anchor="w")
        self._chart_type = tk.StringVar(value="histogram")
        chart_options = [
            ("Гистограмма", "histogram"),
            ("Диаграмма рассеяния", "scatter"),
            ("Выживаемость (столбцы)", "survival_bar"),
            ("Boxplot", "boxplot"),
        ]
        for label, value in chart_options:
            ttk.Radiobutton(
                left, text=label, variable=self._chart_type, value=value
            ).pack(anchor="w")

        ttk.Separator(left, orient="horizontal").pack(fill="x", pady=8)

        # Параметры гистограммы / scatter / boxplot
        ttk.Label(left, text="Числовой признак (ось X / значение):").pack(anchor="w")
        self._x_combo = ttk.Combobox(left, state="readonly", width=20)
        self._x_combo.pack(anchor="w", pady=(0, 6))

        ttk.Label(left, text="Числовой признак (ось Y, для scatter):").pack(
            anchor="w"
        )
        self._y_combo = ttk.Combobox(left, state="readonly", width=20)
        self._y_combo.pack(anchor="w", pady=(0, 6))

        ttk.Label(left, text="Значение (для boxplot):").pack(anchor="w")
        self._val_combo = ttk.Combobox(left, state="readonly", width=20)
        self._val_combo.pack(anchor="w", pady=(0, 6))

        ttk.Label(left, text="Категория (для bar / boxplot):").pack(anchor="w")
        self._group_combo = ttk.Combobox(left, state="readonly", width=20)
        self._group_combo.pack(anchor="w", pady=(0, 6))

        ttk.Label(left, text="Группа для boxplot:").pack(anchor="w")
        self._box_group_combo = ttk.Combobox(left, state="readonly", width=20)
        self._box_group_combo.pack(anchor="w", pady=(0, 6))

        ttk.Separator(left, orient="horizontal").pack(fill="x", pady=8)

        ttk.Button(left, text="Построить график", command=self._build_chart).pack(
            fill="x", pady=3
        )
        ttk.Button(left, text="Сохранить PNG", command=self._save_chart).pack(
            fill="x", pady=3
        )

        # Правая область предпросмотра
        self._preview_frame = ttk.LabelFrame(self, text="Предпросмотр")
        self._preview_frame.pack(
            side="left", fill="both", expand=True, padx=(0, 10), pady=10
        )

    def _build_chart(self) -> None:
        """Строит выбранный тип графика и отображает в окне предпросмотра."""
        if self.df is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите данные.")
            return

        ctype = self._chart_type.get()
        try:
            if ctype == "histogram":
                col = self._x_combo.get()
                if not col:
                    raise ValueError("Выберите признак для гистограммы.")
                fig = plot_histogram(self.df, col)

            elif ctype == "scatter":
                x_col = self._x_combo.get()
                y_col = self._y_combo.get()
                if not x_col or not y_col:
                    raise ValueError("Выберите признаки для диаграммы рассеяния.")
                fig = plot_scatter(self.df, x_col, y_col)

            elif ctype == "survival_bar":
                group = self._group_combo.get()
                if not group:
                    raise ValueError("Выберите категорию для столбчатой диаграммы.")
                fig = plot_survival_bar(self.df, group)

            elif ctype == "boxplot":
                val = self._val_combo.get()
                group = self._box_group_combo.get()
                if not val or not group:
                    raise ValueError("Выберите признак и группу для boxplot.")
                fig = plot_boxplot(self.df, val, group)

            else:
                raise ValueError("Неизвестный тип графика.")

        except Exception as exc:
            messagebox.showerror("Ошибка построения", str(exc))
            return

        self._current_fig = fig
        self._show_figure(fig)

    def _show_figure(self, fig) -> None:
        """Встраивает Figure в виджет предпросмотра.

        Args:
            fig: Объект matplotlib Figure.
        """
        # Удаляем старый canvas
        if self._canvas_widget:
            self._canvas_widget.get_tk_widget().destroy()

        canvas = FigureCanvasTkAgg(fig, master=self._preview_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        self._canvas_widget = canvas

    def _save_chart(self) -> None:
        """Сохраняет текущий график в PNG-файл."""
        if self._current_fig is None:
            messagebox.showwarning("Предупреждение", "Сначала постройте график.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG изображение", "*.png")],
            initialfile="chart.png",
        )
        if path:
            save_figure(self._current_fig, path)
            messagebox.showinfo("Готово", f"График сохранён:\n{path}")
