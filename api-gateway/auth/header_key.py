from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader

from settings import API_KEY


api_key_header = APIKeyHeader(name="X-API-Key")

def get_api_key(x_api_key: str = Security(api_key_header)):
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API Key",
        )