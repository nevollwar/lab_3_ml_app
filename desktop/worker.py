from PySide6.QtCore import QThread, Signal
from services.prediction_service import PredictionService


class PredictWorker(QThread):
    finished_ok = Signal(str)
    failed = Signal(str)
    proba_calculated = Signal(float)

    def __init__(self, service: PredictionService, raw_input: str, parent=None):
        super().__init__(parent)
        self.service = service
        self.raw_input = raw_input

    def run(self):
        try:
            # time.sleep(2) для проверки отзывчивости интерфейса
            result_text, proba = self.service.run(self.raw_input)
            self.proba_calculated.emit(proba)
            self.finished_ok.emit(result_text)
        except Exception as e:
            self.failed.emit(str(e))