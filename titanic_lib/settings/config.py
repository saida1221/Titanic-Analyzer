import configparser
import os
from typing import Any, Dict

# Путь к файлу конфигурации по умолчанию
DEFAULT_CONFIG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    "config.ini",
)

# Значения по умолчанию на случай отсутствия файла
DEFAULT_CONFIG: Dict[str, Dict[str, str]] = {
    "Paths": {
        "data_dir": "data",
        "output_reports_dir": "output/reports",
        "output_graphics_dir": "output/graphics",
        "output_predictions_dir": "output/predictions",
    },
    "Interface": {
        "font_family": "Calibri",
        "font_size": "11",
        "window_width": "1280",
        "window_height": "800",
        "theme": "light",
        "bg_color": "#f5f5f5",
        "accent_color": "#1565c0",
        "text_color": "#212121",
    },
    "Model": {
        "default_algorithm": "random_forest",
        "test_size": "0.2",
        "random_state": "42",
    },
}


class AppConfig:
    """Хранит и управляет конфигурацией приложения.

    Attributes:
        path (str): Путь к INI-файлу.
        parser (ConfigParser): Объект configparser.
    """

    def __init__(self, path: str = DEFAULT_CONFIG_PATH) -> None:
        """Инициализирует конфигурацию, загружая INI-файл или умолчания.

        Args:
            path: Путь к INI-файлу конфигурации.
        """
        self.path = path
        self.parser = configparser.ConfigParser()
        self._load_defaults()
        if os.path.exists(path):
            self.parser.read(path, encoding="utf-8")

    def _load_defaults(self) -> None:
        """Заполняет parser значениями по умолчанию."""
        for section, options in DEFAULT_CONFIG.items():
            if not self.parser.has_section(section):
                self.parser.add_section(section)
            for key, value in options.items():
                self.parser.set(section, key, value)

    def get(self, section: str, key: str) -> str:
        """Возвращает строковое значение параметра конфигурации.

        Args:
            section: Секция INI-файла.
            key: Ключ параметра.

        Returns:
            Строковое значение параметра.
        """
        return self.parser.get(section, key)

    def get_int(self, section: str, key: str) -> int:
        """Возвращает целочисленное значение параметра.

        Args:
            section: Секция INI-файла.
            key: Ключ параметра.

        Returns:
            Целочисленное значение параметра.
        """
        return self.parser.getint(section, key)

    def get_float(self, section: str, key: str) -> float:
        """Возвращает числовое (float) значение параметра.

        Args:
            section: Секция INI-файла.
            key: Ключ параметра.

        Returns:
            Число с плавающей точкой.
        """
        return self.parser.getfloat(section, key)

    def set(self, section: str, key: str, value: Any) -> None:
        """Устанавливает значение параметра (в памяти, не сохраняет на диск).

        Args:
            section: Секция INI-файла.
            key: Ключ параметра.
            value: Новое значение (будет приведено к строке).
        """
        if not self.parser.has_section(section):
            self.parser.add_section(section)
        self.parser.set(section, key, str(value))

    def save(self) -> None:
        """Сохраняет текущую конфигурацию в INI-файл."""
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as fh:
            self.parser.write(fh)

    def as_dict(self) -> Dict[str, Dict[str, str]]:
        """Возвращает всю конфигурацию в виде словаря секций и параметров.

        Returns:
            Словарь вида {секция: {ключ: значение}}.
        """
        return {
            section: dict(self.parser[section])
            for section in self.parser.sections()
        }
