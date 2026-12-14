from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"

# Пути к файлам моделей
MODEL_PATHS = {
    "Logistic Regression": MODELS_DIR / "logreg.joblib",
    "Random Forest": MODELS_DIR / "rf.joblib"
}

# Имена классов для датасета Iris
TARGET_NAMES = ["Setosa", "Versicolour", "Virginica"]