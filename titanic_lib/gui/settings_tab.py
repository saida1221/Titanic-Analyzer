"""
settings_tab.py — вкладка «Настройки» графического интерфейса.

Позволяет изменять параметры интерфейса (шрифт, цвета, размер окна)
и пути сохранения, а также записывать настройки в INI-файл.
"""

import tkinter as tk
from tkinter import ttk, colorchooser, messagebox
from titanic_lib.settings.config import AppConfig


class SettingsTab(ttk.Frame):
    """Вкладка настроек приложения.

    Attributes:
        cfg (AppConfig): Объект конфигурации приложения.
    """

    def __init__(
        self,
        parent: tk.Widget,
        cfg: AppConfig,
        on_apply: callable,
        **kwargs,
    ) -> None:
        """Создаёт вкладку «Настройки».

        Args:
            parent: Родительский виджет.
            cfg: Объект конфигурации AppConfig.
            on_apply: Коллбэк, вызываемый после применения настроек.
            **kwargs: Дополнительные аргументы ttk.Frame.
        """
        super().__init__(parent, **kwargs)
        self.cfg = cfg
        self._on_apply = on_apply
        self._vars: dict = {}
        self._build_ui()

    def _build_ui(self) -> None:
        """Строит интерфейс вкладки."""
        canvas = tk.Canvas(self)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        self._scroll_frame = ttk.Frame(canvas)

        self._scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
        )

        canvas.create_window((0, 0), window=self._scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        frame = self._scroll_frame

        # --- Секция: Интерфейс ---
        ttk.Label(
            frame, text="Параметры интерфейса", font=("TkDefaultFont", 11, "bold")
        ).grid(row=0, column=0, columnspan=3, sticky="w", padx=10, pady=(10, 4))

        iface_fields = [
            ("Шрифт:", "Interface", "font_family"),
            ("Размер шрифта:", "Interface", "font_size"),
            ("Ширина окна (px):", "Interface", "window_width"),
            ("Высота окна (px):", "Interface", "window_height"),
        ]
        for i, (label, section, key) in enumerate(iface_fields, start=1):
            ttk.Label(frame, text=label).grid(
                row=i, column=0, sticky="w", padx=10, pady=3
            )
            var = tk.StringVar(value=self.cfg.get(section, key))
            self._vars[(section, key)] = var
            ttk.Entry(frame, textvariable=var, width=20).grid(
                row=i, column=1, sticky="w", pady=3
            )

        # Цвета с кнопкой выбора
        color_fields = [
            ("Цвет фона:", "Interface", "bg_color"),
            ("Акцентный цвет:", "Interface", "accent_color"),
            ("Цвет текста:", "Interface", "text_color"),
        ]
        for i, (label, section, key) in enumerate(color_fields, start=len(iface_fields) + 1):
            ttk.Label(frame, text=label).grid(
                row=i, column=0, sticky="w", padx=10, pady=3
            )
            var = tk.StringVar(value=self.cfg.get(section, key))
            self._vars[(section, key)] = var
            entry = ttk.Entry(frame, textvariable=var, width=12)
            entry.grid(row=i, column=1, sticky="w", pady=3)
            # Кнопка выбора цвета
            btn = ttk.Button(
                frame,
                text="Выбрать…",
                command=lambda v=var: self._pick_color(v),
            )
            btn.grid(row=i, column=2, padx=4)

        sep_row = len(iface_fields) + len(color_fields) + 1
        ttk.Separator(frame, orient="horizontal").grid(
            row=sep_row, column=0, columnspan=3, sticky="ew", padx=10, pady=8
        )

        # --- Секция: Пути ---
        ttk.Label(
            frame, text="Пути сохранения", font=("TkDefaultFont", 11, "bold")
        ).grid(row=sep_row + 1, column=0, columnspan=3, sticky="w", padx=10, pady=(0, 4))

        path_fields = [
            ("Папка данных:", "Paths", "data_dir"),
            ("Папка отчётов:", "Paths", "output_reports_dir"),
            ("Папка графиков:", "Paths", "output_graphics_dir"),
            ("Папка предсказаний:", "Paths", "output_predictions_dir"),
        ]
        for i, (label, section, key) in enumerate(path_fields, start=sep_row + 2):
            ttk.Label(frame, text=label).grid(
                row=i, column=0, sticky="w", padx=10, pady=3
            )
            var = tk.StringVar(value=self.cfg.get(section, key))
            self._vars[(section, key)] = var
            ttk.Entry(frame, textvariable=var, width=40).grid(
                row=i, column=1, columnspan=2, sticky="w", pady=3
            )

        sep2_row = sep_row + 2 + len(path_fields)
        ttk.Separator(frame, orient="horizontal").grid(
            row=sep2_row, column=0, columnspan=3, sticky="ew", padx=10, pady=8
        )

        # --- Секция: Модель ---
        ttk.Label(
            frame, text="Параметры модели по умолчанию", font=("TkDefaultFont", 11, "bold")
        ).grid(row=sep2_row + 1, column=0, columnspan=3, sticky="w", padx=10, pady=(0, 4))

        model_fields = [
            ("Алгоритм по умолчанию:", "Model", "default_algorithm"),
            ("Доля тестовой выборки:", "Model", "test_size"),
            ("Random state:", "Model", "random_state"),
        ]
        for i, (label, section, key) in enumerate(model_fields, start=sep2_row + 2):
            ttk.Label(frame, text=label).grid(
                row=i, column=0, sticky="w", padx=10, pady=3
            )
            var = tk.StringVar(value=self.cfg.get(section, key))
            self._vars[(section, key)] = var
            ttk.Entry(frame, textvariable=var, width=20).grid(
                row=i, column=1, sticky="w", pady=3
            )

        btn_row = sep2_row + 2 + len(model_fields)
        btn_frame = ttk.Frame(frame)
        btn_frame.grid(row=btn_row, column=0, columnspan=3, pady=12, padx=10, sticky="w")

        ttk.Button(
            btn_frame, text="Применить и сохранить", command=self._save_settings
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            btn_frame, text="Сбросить к умолчаниям", command=self._reset_settings
        ).pack(side="left")

    def _pick_color(self, var: tk.StringVar) -> None:
        """Открывает диалог выбора цвета и записывает HEX-код в переменную.

        Args:
            var: Переменная tk.StringVar для записи выбранного цвета.
        """
        current = var.get() or "#ffffff"
        _, hex_color = colorchooser.askcolor(color=current, title="Выберите цвет")
        if hex_color:
            var.set(hex_color)

    def _save_settings(self) -> None:
        """Сохраняет все изменённые параметры в INI-файл и вызывает коллбэк."""
        for (section, key), var in self._vars.items():
            self.cfg.set(section, key, var.get())
        self.cfg.save()
        messagebox.showinfo("Настройки", "Настройки сохранены в config.ini.\nНекоторые изменения вступят в силу при следующем запуске.")
        self._on_apply()

    def _reset_settings(self) -> None:
        """Сбрасывает значения виджетов к значениям по умолчанию."""
        from titanic_lib.settings.config import DEFAULT_CONFIG

        for (section, key), var in self._vars.items():
            default = DEFAULT_CONFIG.get(section, {}).get(key, "")
            var.set(default)
