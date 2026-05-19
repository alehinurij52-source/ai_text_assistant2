import logging
from fastapi import APIRouter, HTTPException, status
from app.db import get_pool
from app.schemas import HistoryItem
from typing import List
import json

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/history", response_model=List[HistoryItem])
async def get_history(limit: int = 20, page: int = 1):
    """Возвращает последние запросы с пагинацией (доп. задание)"""
    offset = (page - 1) * limit
    pool = await get_pool()
    try:
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT id, input_text, result_text, model_name, created_at FROM requests_history ORDER BY created_at DESC LIMIT $1 OFFSET $2",
                limit, offset
            )
            result = []
            for row in rows:
                # result_text хранится как JSON, но можно отдавать как строку
                result.append(HistoryItem(
                    id=row['id'],
                    input_text=row['input_text'],
                    result_text=row['result_text'],
                    model_name=row['model_name'],
                    created_at=row['created_at']
                ))
            return result
    except Exception as e:
        logger.error(f"Ошибка получения истории: {e}")
        raise HTTPException(status_code=500, detail="Ошибка базы данных")

@router.get("/history/{item_id}", response_model=HistoryItem)
async def get_history_item(item_id: int):
    pool = await get_pool()
    try:
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT id, input_text, result_text, model_name, created_at FROM requests_history WHERE id = $1",
                item_id
            )
            if not row:
                raise HTTPException(status_code=404, detail="Запись не найдена")
            return HistoryItem(
                id=row['id'],
                input_text=row['input_text'],
                result_text=row['result_text'],
                model_name=row['model_name'],
                created_at=row['created_at']
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Ошибка получения записи {item_id}: {e}")
        raise HTTPException(status_code=500, detail="Ошибка базы данных")