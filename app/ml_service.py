import os
import logging
from transformers import pipeline

logger = logging.getLogger(__name__)

# Получаем имя модели из переменной окружения
MODEL_NAME = os.getenv("HF_MODEL", "distilbert-base-uncased-finetuned-sst-2-english")

# Глобальный объект пайплайна
_pipeline = None

def load_model():
    global _pipeline
    if _pipeline is None:
        try:
            logger.info(f"Загрузка модели {MODEL_NAME}...")
            _pipeline = pipeline("sentiment-analysis", model=MODEL_NAME)
            logger.info("Модель загружена успешно")
        except Exception as e:
            logger.error(f"Ошибка загрузки модели: {e}")
            raise
    return _pipeline

def analyze_sentiment(text: str):
    """Возвращает tuple (label, score)"""
    pipe = load_model()
    result = pipe(text)[0]
    label = result['label']
    score = result['score']
    # Приводим label к удобному виду (иногда 'POSITIVE'/'NEGATIVE')
    return label, score