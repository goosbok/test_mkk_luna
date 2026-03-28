FROM python:3.11-slim

WORKDIR /app

RUN apt update && apt install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY api-gateway/requirements.txt ./api-gateway-requirements.txt
COPY database/requirements.txt ./database-requirements.txt

RUN pip install --no-cache-dir \
    -r api-gateway-requirements.txt \
    -r database-requirements.txt

COPY database/ /app/database/

COPY api-gateway/ /app/

EXPOSE 8000

CMD ["python", "main.py"]