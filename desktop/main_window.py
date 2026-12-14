from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QLabel, QComboBox, QProgressBar, QFrame
)
from PySide6.QtCore import Qt
from config import MODEL_PATHS
from services.prediction_service import PredictionService
from desktop.worker import PredictWorker

STYLE_SHEET = """
QMainWindow {
    background-color: #1e1e24;
}
QLabel {
    color: #e0e0e0;
    font-size: 13px;
}
QComboBox {
    background-color: #2b2b36;
    color: #ffffff;
    border: 1px solid #3d3d4e;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 13px;
}
QComboBox::drop-down {
    border: none;
    width: 20px;
}
QComboBox QAbstractItemView {
    background-color: #2b2b36;
    color: #ffffff;
    selection-background-color: #4361ee;
    border: 1px solid #3d3d4e;
}
QLineEdit {
    background-color: #2b2b36;
    color: #ffffff;
    border: 1px solid #3d3d4e;
    border-radius: 6px;
    padding: 8px 12px;
    font-size: 13px;
}
QLineEdit:focus {
    border: 1px solid #4361ee;
}
QPushButton#btn_predict {
    background-color: #4361ee;
    color: #ffffff;
    font-weight: bold;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 13px;
}
QPushButton#btn_predict:hover {
    background-color: #3a53d0;
}
QPushButton#btn_predict:disabled {
    background-color: #2f354a;
    color: #7d8597;
}
QPushButton#btn_clear {
    background-color: #2b2b36;
    color: #cfd2dc;
    border: 1px solid #3d3d4e;
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 13px;
}
QPushButton#btn_clear:hover {
    background-color: #353544;
}
QProgressBar {
    background-color: #2b2b36;
    color: #ffffff;
    border-radius: 6px;
    text-align: center;
    font-size: 12px;
    height: 18px;
    border: 1px solid #3d3d4e;
}
QProgressBar::chunk {
    background-color: #4cc9f0;
    border-radius: 5px;
}
QFrame#card {
    background-color: #262630;
    border: 1px solid #353545;
    border-radius: 8px;
}
"""


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Классификатор Iris")
        self.setFixedSize(460, 340)
        self.setStyleSheet(STYLE_SHEET)

        self.service = PredictionService("Logistic Regression")
        self.worker = None

        self.setup_ui()

    def setup_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(14)

        model_box = QHBoxLayout()
        model_label = QLabel("Модель:")
        self.model_combo = QComboBox()
        self.model_combo.addItems(list(MODEL_PATHS.keys()))
        self.model_combo.currentTextChanged.connect(self.on_model_changed)
        model_box.addWidget(model_label)
        model_box.addWidget(self.model_combo, 1)
        main_layout.addLayout(model_box)

        self.feature_input = QLineEdit()
        self.feature_input.setPlaceholderText("Признаки через запятую: 5.1, 3.5, 1.4, 0.2")
        main_layout.addWidget(self.feature_input)

        btn_box = QHBoxLayout()
        self.btn_predict = QPushButton("Предсказать")
        self.btn_predict.setObjectName("btn_predict")
        self.btn_predict.clicked.connect(self.on_predict_clicked)

        self.btn_clear = QPushButton("Очистить")
        self.btn_clear.setObjectName("btn_clear")
        self.btn_clear.clicked.connect(self.on_clear_clicked)

        btn_box.addWidget(self.btn_predict)
        btn_box.addWidget(self.btn_clear)
        main_layout.addLayout(btn_box)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        self.progress.setAlignment(Qt.AlignCenter)
        self.progress.setFormat("Вероятность: %p%")
        main_layout.addWidget(self.progress)

        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(12, 12, 12, 12)

        self.result_label = QLabel("Результат появится здесь")
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setWordWrap(True)
        self.result_label.setStyleSheet("font-size: 14px; font-weight: 500;")
        card_layout.addWidget(self.result_label)

        main_layout.addWidget(card)

    def on_model_changed(self, model_name: str):
        self.service.change_model(model_name)
        self.result_label.setText(f"Выбрана модель: {model_name}")

    def on_predict_clicked(self):
        text = self.feature_input.text()

        self.btn_predict.setEnabled(False)
        self.result_label.setText("Вычисление...")
        self.progress.setValue(0)

        self.worker = PredictWorker(self.service, text)
        self.worker.finished_ok.connect(self.on_success)
        self.worker.failed.connect(self.on_error)
        self.worker.proba_calculated.connect(self.progress.setValue)
        self.worker.finished.connect(self.worker.deleteLater)
        self.worker.start()

    def on_success(self, text: str):
        self.result_label.setStyleSheet("color: #4cc9f0; font-size: 14px; font-weight: 500;")
        self.result_label.setText(text)
        self.btn_predict.setEnabled(True)

    def on_error(self, message: str):
        self.result_label.setStyleSheet("color: #ff6b6b; font-size: 13px;")
        self.result_label.setText(f"Ошибка: {message}")
        self.progress.setValue(0)
        self.btn_predict.setEnabled(True)

    def on_clear_clicked(self):
        self.feature_input.clear()
        self.result_label.setStyleSheet("color: #e0e0e0; font-size: 14px;")
        self.result_label.setText("Результат появится здесь")
        self.progress.setValue(0)