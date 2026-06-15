"""
data_tab.py — вкладка «Данные» графического интерфейса.

Реализует раздел загрузки CSV-файла, предпросмотра таблицы
и отображения информации о датасете (столбцы, типы, пропуски).
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from typing import Callable, Optional
import pandas as pd


class DataTab(ttk.Frame):
    """Вкладка загрузки и просмотра датасета.

    Attributes:
        on_data_loaded (Callable): Коллбэк, вызываемый после успешной загрузки.
        df (Optional[pd.DataFrame]): Загруженный датафрейм.
    """

    def __init__(
        self,
        parent: tk.Widget,
        on_data_loaded: Callable[[pd.DataFrame], None],
        style_cfg: dict,
        **kwargs,
    ) -> None:
        """Создаёт вкладку «Данные».

        Args:
            parent: Родительский виджет.
            on_data_loaded: Функция-коллбэк, получающая загруженный DataFrame.
            style_cfg: Словарь настроек стиля из AppConfig.
            **kwargs: Дополнительные аргументы ttk.Frame.
        """
        super().__init__(parent, **kwargs)
        self.on_data_loaded = on_data_loaded
        self.df: Optional[pd.DataFrame] = None
        self._style = style_cfg
        self._build_ui()

    def _build_ui(self) -> None:
        """Создаёт все виджеты вкладки."""
        # --- Панель управления (верхняя) ---
        top = ttk.Frame(self)
        top.pack(fill="x", padx=10, pady=8)

        ttk.Label(top, text="CSV-файл:").pack(side="left")
        self._path_var = tk.StringVar(value="— файл не выбран —")
        ttk.Entry(top, textvariable=self._path_var, width=60, state="readonly").pack(
            side="left", padx=6
        )
        ttk.Button(top, text="Выбрать файл…", command=self._choose_file).pack(
            side="left", padx=4
        )
        ttk.Button(top, text="Загрузить", command=self._load_file).pack(
            side="left", padx=4
        )

        # --- Разделитель ---
        ttk.Separator(self, orient="horizontal").pack(fill="x", padx=10, pady=4)

        # --- Область предпросмотра (PanedWindow: таблица + инфо) ---
        paned = ttk.PanedWindow(self, orient="vertical")
        paned.pack(fill="both", expand=True, padx=10, pady=4)

        # Таблица предпросмотра
        preview_frame = ttk.LabelFrame(paned, text="Предпросмотр (первые 50 строк)")
        paned.add(preview_frame, weight=3)
        self._build_preview_table(preview_frame)

        # Информация о датасете
        info_frame = ttk.LabelFrame(paned, text="Информация о данных")
        paned.add(info_frame, weight=2)
        self._build_info_panel(info_frame)

    def _build_preview_table(self, parent: tk.Widget) -> None:
        """Создаёт Treeview для предпросмотра строк.

        Args:
            parent: Родительский виджет.
        """
        scrollbar_x = ttk.Scrollbar(parent, orient="horizontal")
        scrollbar_y = ttk.Scrollbar(parent, orient="vertical")
        self._tree = ttk.Treeview(
            parent,
            xscrollcommand=scrollbar_x.set,
            yscrollcommand=scrollbar_y.set,
            selectmode="browse",
        )
        scrollbar_x.config(command=self._tree.xview)
        scrollbar_y.config(command=self._tree.yview)

        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")
        self._tree.pack(fill="both", expand=True)

    def _build_info_panel(self, parent: tk.Widget) -> None:
        """Создаёт текстовое поле для вывода информации о датасете.

        Args:
            parent: Родительский виджет.
        """
        sb = ttk.Scrollbar(parent, orient="vertical")
        self._info_text = tk.Text(
            parent,
            wrap="none",
            state="disabled",
            font=(self._style.get("font_family", "Courier"), 10),
            yscrollcommand=sb.set,
        )
        sb.config(command=self._info_text.yview)
        sb.pack(side="right", fill="y")
        self._info_text.pack(fill="both", expand=True)

    def _choose_file(self) -> None:
        """Открывает диалог выбора CSV-файла."""
        path = filedialog.askopenfilename(
            title="Выберите CSV-файл",
            filetypes=[("CSV файлы", "*.csv"), ("Все файлы", "*.*")],
        )
        if path:
            self._path_var.set(path)

    def _load_file(self) -> None:
        """Загружает CSV и обновляет предпросмотр и информацию."""
        from titanic_lib.data.loader import load_csv, get_dataset_info, get_numeric_stats

        path = self._path_var.get()
        if not path or path.startswith("—"):
            messagebox.showwarning("Предупреждение", "Сначала выберите файл.")
            return
        try:
            df = load_csv(path)
        except Exception as exc:
            messagebox.showerror("Ошибка загрузки", str(exc))
            return

        self.df = df
        self._populate_preview(df)
        self._populate_info(df, get_dataset_info(df), get_numeric_stats(df))
        self.on_data_loaded(df)

    def _populate_preview(self, df: pd.DataFrame, max_rows: int = 50) -> None:
        """Заполняет Treeview первыми строками датасета.

        Args:
            df: DataFrame для отображения.
            max_rows: Максимальное количество отображаемых строк.
        """
        self._tree.delete(*self._tree.get_children())
        cols = list(df.columns)
        self._tree["columns"] = cols
        self._tree["show"] = "headings"

        for col in cols:
            self._tree.heading(col, text=col)
            self._tree.column(col, width=100, minwidth=60, anchor="center")

        for _, row in df.head(max_rows).iterrows():
            self._tree.insert("", "end", values=list(row))

    def _populate_info(
        self,
        df: pd.DataFrame,
        info: dict,
        stats,
    ) -> None:
        """Заполняет текстовое поле информацией о датасете.

        Args:
            df: DataFrame с данными.
            info: Словарь из get_dataset_info().
            stats: DataFrame из get_numeric_stats().
        """
        lines = [
            f"Строк: {info['rows']}    Столбцов: {info['columns']}",
            "",
            f"{'Столбец':<20} {'Тип':<15} {'Пропуски':>8} {'% пропусков':>12}",
            "-" * 60,
        ]
        for col in info["column_names"]:
            lines.append(
                f"{col:<20} {info['dtypes'][col]:<15} "
                f"{info['missing'][col]:>8} {info['missing_pct'][col]:>11.2f}%"
            )

        if not stats.empty:
            lines += ["", "Описательная статистика числовых признаков:", "-" * 60]
            lines.append(stats.to_string())

        text = "\n".join(lines)
        self._info_text.config(state="normal")
        self._info_text.delete("1.0", "end")
        self._info_text.insert("end", text)
        self._info_text.config(state="disabled")
