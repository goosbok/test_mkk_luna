from fastapi import FastAPI, Depends
from contextlib import asynccontextmanager
import uvicorn

from routes import api_v1
from auth.header_key import get_api_key
from settings import HOST, PORT
from producer import broker

# Импортируем маршруты, чтобы они зарегистрировались на роутере
from routes import payments  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle: запуск и остановка broker"""
    print("Запуск API")
    await broker.start()
    print("RabbitMQ broker подключен")
    yield
    await broker.close()
    print("RabbitMQ broker отключен")

app = FastAPI(
    title="API Gateway",
    dependencies=[Depends(get_api_key)],
    lifespan=lifespan
)

app.include_router(api_v1)

@app.get("/")
async def root():
    return {"message": "Hello World"}


if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=PORT)