"""
Скрипт для создания простой ML-модели (логистическая регрессия)
для демонстрационных целей.
"""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.datasets import make_classification
import joblib
import os

def create_sample_model():
    """Создает и сохраняет простую модель классификации."""
    
    # Генерируем синтетические данные
    X, y = make_classification(
        n_samples=1000,
        n_features=4,
        n_informative=3,
        n_redundant=1,
        n_classes=2,
        random_state=42
    )
    
    # Обучаем логистическую регрессию
    model = LogisticRegression(random_state=42)
    model.fit(X, y)
    
    # Сохраняем модель
    models_dir = os.path.dirname(os.path.abspath(__file__))
    model_path = os.path.join(models_dir, 'model.pkl')
    joblib.dump(model, model_path)
    
    print(f"Модель сохранена: {model_path}")
    print(f"Точность на обучающей выборке: {model.score(X, y):.4f}")
    
    # Тестовое предсказание
    test_features = [0.5, -0.2, 0.8, 0.1]
    prediction = model.predict([test_features])[0]
    proba = model.predict_proba([test_features])[0]
    confidence = max(proba)
    
    print(f"Тестовое предсказание для {test_features}:")
    print(f"  Класс: {prediction}, Уверенность: {confidence:.4f}")

if __name__ == "__main__":
    create_sample_model()
