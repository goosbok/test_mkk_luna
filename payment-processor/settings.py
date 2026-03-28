import os
from dotenv import load_dotenv

load_dotenv()  # Загружаем .env если он есть (для локальной разработки)

RABBITMQ_URL = os.getenv("RABBITMQ_URL")
DATABASE_URL = os.getenv("DATABASE_URL")