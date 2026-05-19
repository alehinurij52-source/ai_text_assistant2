import logging
from fastapi import APIRouter, HTTPException, status
from app.schemas import AnalyzeRequest, AnalyzeResponse
from app.ml_service import analyze_sentiment
from app.db import get_pool
import json

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(request: AnalyzeRequest):
    # Валидация: пустой текст или только пробелы
    if not request.text or not request.text.strip():
        logger.warning("Пустой текст запроса")
        raise HTTPException(status_code=400, detail="Текст не может быть пустым")
    
    # Ограничение длины (дополнительно, но можно и без)
    if len(request.text) > 500:
        raise HTTPException(status_code=400, detail="Максимум 500 символов")
    
    try:
        label, score = analyze_sentiment(request.text)
    except Exception as e:
        logger.error(f"Ошибка модели: {e}")
        raise HTTPException(status_code=500, detail="Ошибка при обработке текста моделью")
    
    # Сохраняем в БД
    pool = await get_pool()
    try:
        async with pool.acquire() as conn:
            result_text = json.dumps({"label": label, "score": score})  # сохраняем как JSON строку
            await conn.execute(
                "INSERT INTO requests_history (input_text, result_text, model_name) VALUES ($1, $2, $3)",
                request.text, result_text, "distilbert-base-uncased-finetuned-sst-2-english"
            )
            logger.info(f"Сохранён запрос: {request.text[:50]}... -> {label}")
    except Exception as e:
        logger.error(f"Ошибка БД при сохранении: {e}")
        raise HTTPException(status_code=500, detail="Ошибка базы данных")
    
    return AnalyzeResponse(result=label, score=score)