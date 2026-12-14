from pathlib import Path
from typing import Any, Dict
import numpy as np
from ml.model_loader import ModelLoader


class Predictor:
    """Класс для выполнения инференса с проверкой признаков."""

    def __init__(self, model_path: Path | str):
        self.model_path = Path(model_path)
        self.model = ModelLoader.load(self.model_path)

        # Проверяем, сколько признаков ожидает scikit-learn модель
        if not hasattr(self.model, "n_features_in_"):
            raise AttributeError("Модель не содержит атрибут n_features_in_")
        self.expected_features: int = self.model.n_features_in_

    def predict(self, features: list[float]) -> Dict[str, Any]:
        """
        Выполняет предсказание.
        Возвращает словарь: {'prediction': int/str, 'proba': float | None}
        """
        # Валидация количества признаков
        if len(features) != self.expected_features:
            raise ValueError(
                f"Неверное число признаков: ожидалось {self.expected_features}, получено {len(features)}"
            )

        data = np.array(features, dtype=float).reshape(1, -1)
        pred = self.model.predict(data)[0]

        proba = None
        # Если модель поддерживает расчет вероятностей (классификаторы)
        if hasattr(self.model, "predict_proba"):
            probabilities = self.model.predict_proba(data)[0]
            proba = float(np.max(probabilities))  # Максимальная уверенность модели

        return {
            "prediction": pred,
            "proba": proba
        }