from typing import Tuple
from config import MODEL_PATHS, TARGET_NAMES
from ml.predictor import Predictor


class PredictionService:
    """Сервис бизнес-логики: парсинг ввода, вызов предиктора и возврат результата."""

    def __init__(self, initial_model_name: str = "Logistic Regression"):
        self.current_model_name = initial_model_name
        self.predictor = self._init_predictor(initial_model_name)

    def _init_predictor(self, model_name: str) -> Predictor:
        if model_name not in MODEL_PATHS:
            raise ValueError(f"Неизвестная модель: {model_name}")
        return Predictor(MODEL_PATHS[model_name])

    def change_model(self, model_name: str) -> None:
        """Смена активной модели (для ComboBox)."""
        if model_name != self.current_model_name:
            self.predictor = self._init_predictor(model_name)
            self.current_model_name = model_name

    def run(self, raw_input: str) -> Tuple[str, float]:
        """
        Принимает строку с признаками.
        Возвращает кортеж: (название_класса, вероятность_в_процентах_для_прогрессбара).
        """
        # 1. Проверка на пустую строку
        if not raw_input or not raw_input.strip():
            raise ValueError("Ошибка: строка ввода пуста.")

        # 2. Парсинг и проверка на нечисловые символы
        raw_values = raw_input.split(",")
        parsed_features = []
        for val in raw_values:
            cleaned = val.strip()
            if not cleaned:
                continue
            try:
                parsed_features.append(float(cleaned))
            except ValueError:
                raise ValueError(f"Ошибка: значение '{cleaned}' не является числом.")

        if not parsed_features:
            raise ValueError("Ошибка: не удалось извлечь признаки из строки.")

        # 3. Инференс
        result = self.predictor.predict(parsed_features)
        pred_idx = int(result["prediction"])
        class_name = TARGET_NAMES[pred_idx] if pred_idx < len(TARGET_NAMES) else f"Класс {pred_idx}"

        proba_val = result.get("proba")
        proba_percent = round(proba_val * 100, 2) if proba_val is not None else 0.0

        # Возвращаем просто понятный результат без лишней лирики
        formatted_text = f"Класс: {class_name} | Вероятность: {proba_percent}%"
        return formatted_text, proba_percent