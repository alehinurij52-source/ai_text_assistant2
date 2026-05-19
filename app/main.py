import logging
from fastapi import FastAPI
from app.routes import analyze, history
from app.db import init_db

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Text Assistant API")

# Подключение роутов
app.include_router(analyze.router)
app.include_router(history.router)

@app.on_event("startup")
async def startup_event():
    logger.info("Запуск сервиса...")
    await init_db()
    logger.info("Сервис запущен")

@app.get("/health")
async def health_check():
    return {"status": "ok"}