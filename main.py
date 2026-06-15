import os
import sys
import tkinter as tk
from tkinter import ttk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from titanic_lib.settings.config import AppConfig
from titanic_lib.gui.data_tab import DataTab
from titanic_lib.gui.reports_tab import ReportsTab
from titanic_lib.gui.plots_tab import PlotsTab
from titanic_lib.gui.analysis_tab import AnalysisTab
from titanic_lib.gui.model_tab import ModelTab
from titanic_lib.gui.settings_tab import SettingsTab
from titanic_lib.gui.about_tab import AboutTab


class TitanicApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()

        self.cfg = AppConfig()
        style_cfg = {
            "font_family": self.cfg.get("Interface", "font_family"),
            "font_size": self.cfg.get("Interface", "font_size"),
            "bg_color": self.cfg.get("Interface", "bg_color"),
            "accent_color": self.cfg.get("Interface", "accent_color"),
            "text_color": self.cfg.get("Interface", "text_color"),
        }

        # Параметры главного окна
        self.title("Titanic Analyzer — Анализ датасета Титаника")
        width = self.cfg.get_int("Interface", "window_width")
        height = self.cfg.get_int("Interface", "window_height")
        self.geometry(f"{width}x{height}")
        self.minsize(1024, 640)
        self.configure(bg=self.cfg.get("Interface", "bg_color"))

        self._apply_style(style_cfg)

        self._notebook = ttk.Notebook(self)
        self._notebook.pack(fill="both", expand=True, padx=6, pady=6)

        def on_data_loaded(df):
            self._reports_tab.set_dataframe(df)
            self._plots_tab.set_dataframe(df)
            self._analysis_tab.set_dataframe(df)
            self._model_tab.set_dataframe(df)

        self._data_tab = DataTab(
            self._notebook, on_data_loaded=on_data_loaded, style_cfg=style_cfg
        )
        self._reports_tab = ReportsTab(self._notebook, style_cfg=style_cfg)
        self._plots_tab = PlotsTab(self._notebook, style_cfg=style_cfg)
        self._analysis_tab = AnalysisTab(self._notebook, style_cfg=style_cfg)
        self._model_tab = ModelTab(self._notebook, style_cfg=style_cfg)
        self._settings_tab = SettingsTab(
            self._notebook,
            cfg=self.cfg,
            on_apply=self._on_settings_apply,
        )
        self._about_tab = AboutTab(self._notebook)

        tabs = [
            (self._data_tab, "Данные"),
            (self._reports_tab, "Отчёты"),
            (self._plots_tab, "Графики"),
            (self._analysis_tab, "Анализ факторов"),
            (self._model_tab, "Модель"),
            (self._settings_tab, "Настройки"),
            (self._about_tab, "ℹ Справка"),
        ]
        for tab, label in tabs:
            self._notebook.add(tab, text=label)

        # Строка статуса
        self._status_var = tk.StringVar(value="Готово. Загрузите CSV-файл во вкладке «Данные».")
        status_bar = ttk.Label(
            self,
            textvariable=self._status_var,
            relief="sunken",
            anchor="w",
            padding=(6, 2),
        )
        status_bar.pack(side="bottom", fill="x")

    def _apply_style(self, style_cfg: dict) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")

        font_family = style_cfg.get("font_family", "Calibri")
        try:
            font_size = int(style_cfg.get("font_size", "11"))
        except ValueError:
            font_size = 11

        accent = style_cfg.get("accent_color", "#1565c0")
        bg = style_cfg.get("bg_color", "#f5f5f5")
        fg = style_cfg.get("text_color", "#212121")

        style.configure(".", font=(font_family, font_size), background=bg, foreground=fg)
        style.configure("TNotebook", background=bg)
        style.configure("TNotebook.Tab", padding=(10, 5), font=(font_family, font_size))
        style.map("TNotebook.Tab", background=[("selected", accent)],
                  foreground=[("selected", "white")])
        style.configure("TButton", padding=(8, 4))
        style.configure("TLabelframe.Label", font=(font_family, font_size, "bold"))

    def _on_settings_apply(self) -> None:
        style_cfg = {
            "font_family": self.cfg.get("Interface", "font_family"),
            "font_size": self.cfg.get("Interface", "font_size"),
            "bg_color": self.cfg.get("Interface", "bg_color"),
            "accent_color": self.cfg.get("Interface", "accent_color"),
            "text_color": self.cfg.get("Interface", "text_color"),
        }
        self._apply_style(style_cfg)
        self._status_var.set("Настройки применены.")


def main() -> None:
    app = TitanicApp()
    app.mainloop()


if __name__ == "__main__":
    main()
