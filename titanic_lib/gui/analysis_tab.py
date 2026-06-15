"""
analysis_tab.py — вкладка «Анализ факторов» графического интерфейса.

Отображает матрицу корреляций, сводные таблицы выживаемости
и диаграммы зависимости признаков от выживания.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import Optional
import pandas as pd

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from titanic_lib.analysis.factor_analysis import (
    plot_correlation_heatmap,
    make_survival_crosstab,
    plot_survival_rate_bar,
)
from titanic_lib.plots.charts import save_figure


class AnalysisTab(ttk.Frame):
    """Вкладка факторного анализа выживаемости.

    Attributes:
        df (Optional[pd.DataFrame]): Текущий датасет.
    """

    def __init__(self, parent: tk.Widget, style_cfg: dict, **kwargs) -> None:
        """Создаёт вкладку «Анализ факторов».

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
        """Устанавливает новый датасет.

        Args:
            df: Новый DataFrame.
        """
        self.df = df

    def _build_ui(self) -> None:
        """Строит интерфейс вкладки."""
        # Левая панель
        left = ttk.Frame(self, width=240)
        left.pack(side="left", fill="y", padx=10, pady=10)
        left.pack_propagate(False)

        ttk.Label(left, text="Вид анализа:").pack(anchor="w")
        self._analysis_type = tk.StringVar(value="heatmap")
        options = [
            ("Матрица корреляций", "heatmap"),
            ("Доля выживших по Pclass", "rate_pclass"),
            ("Доля выживших по Sex", "rate_sex"),
            ("Доля выживших по Embarked", "rate_embarked"),
        ]
        for label, value in options:
            ttk.Radiobutton(
                left, text=label, variable=self._analysis_type, value=value
            ).pack(anchor="w")

        ttk.Separator(left, orient="horizontal").pack(fill="x", pady=8)

        ttk.Button(left, text="Построить", command=self._run_analysis).pack(
            fill="x", pady=3
        )
        ttk.Button(left, text="Сохранить PNG", command=self._save_fig).pack(
            fill="x", pady=3
        )

        ttk.Separator(left, orient="horizontal").pack(fill="x", pady=8)

        ttk.Label(left, text="Сводные таблицы выживаемости:").pack(anchor="w")
        ttk.Button(
            left, text="Показать сводные таблицы", command=self._show_crosstabs
        ).pack(fill="x", pady=3)

        # Правая область
        right = ttk.PanedWindow(self, orient="vertical")
        right.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=10)

        self._chart_frame = ttk.LabelFrame(right, text="График")
        right.add(self._chart_frame, weight=3)

        info_frame = ttk.LabelFrame(right, text="Таблицы")
        right.add(info_frame, weight=2)

        sb = ttk.Scrollbar(info_frame, orient="vertical")
        self._table_text = tk.Text(
            info_frame,
            wrap="none",
            state="disabled",
            font=("Courier", 9),
            yscrollcommand=sb.set,
        )
        sb.config(command=self._table_text.yview)
        sb.pack(side="right", fill="y")
        self._table_text.pack(fill="both", expand=True)

    def _run_analysis(self) -> None:
        """Выполняет выбранный вид анализа и обновляет предпросмотр."""
        if self.df is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите данные.")
            return

        atype = self._analysis_type.get()
        try:
            if atype == "heatmap":
                fig = plot_correlation_heatmap(self.df)
            elif atype == "rate_pclass":
                fig = plot_survival_rate_bar(self.df, "Pclass")
            elif atype == "rate_sex":
                fig = plot_survival_rate_bar(self.df, "Sex")
            elif atype == "rate_embarked":
                fig = plot_survival_rate_bar(self.df, "Embarked")
            else:
                raise ValueError("Неизвестный вид анализа.")
        except Exception as exc:
            messagebox.showerror("Ошибка анализа", str(exc))
            return

        self._current_fig = fig
        self._show_figure(fig)

    def _show_figure(self, fig) -> None:
        """Встраивает Figure в виджет предпросмотра.

        Args:
            fig: Объект matplotlib Figure.
        """
        if self._canvas_widget:
            self._canvas_widget.get_tk_widget().destroy()
        canvas = FigureCanvasTkAgg(fig, master=self._chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        self._canvas_widget = canvas

    def _show_crosstabs(self) -> None:
        """Формирует и выводит сводные таблицы выживаемости по категориям."""
        if self.df is None:
            messagebox.showwarning("Предупреждение", "Сначала загрузите данные.")
            return

        crosstabs = make_survival_crosstab(
            self.df, ["Pclass", "Sex", "Embarked"]
        )
        lines = []
        for col, table in crosstabs.items():
            lines.append(f"\nВыживаемость по «{col}»:")
            lines.append("-" * 50)
            lines.append(table.to_string())
            lines.append("")

        text = "\n".join(lines)
        self._table_text.config(state="normal")
        self._table_text.delete("1.0", "end")
        self._table_text.insert("end", text)
        self._table_text.config(state="disabled")

    def _save_fig(self) -> None:
        """Сохраняет текущий график в PNG-файл."""
        if self._current_fig is None:
            messagebox.showwarning("Предупреждение", "Сначала постройте график.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG изображение", "*.png")],
            initialfile="analysis.png",
        )
        if path:
            save_figure(self._current_fig, path)
            messagebox.showinfo("Готово", f"График сохранён:\n{path}")
