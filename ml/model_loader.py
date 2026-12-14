from pathlib import Path
from typing import Any
import joblib


class ModelLoader:
    """Класс для загрузки обученных ML-моделей с диска."""

    @staticmethod
    def load(model_path: Path | str) -> Any:
        path = Path(model_path)
        if not path.exists():
            raise FileNotFoundError(f"Файл модели не найден по пути: {path}")

        try:
            model = joblib.load(path)
            return model
        except Exception as e:
            raise RuntimeError(f"Ошибка при загрузке модели: {e}")