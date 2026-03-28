"""
Тесты для API платежей
Запуск: pytest tests/test_payments_api.py -v
"""
import pytest
from uuid import uuid4
from faker import Faker

fake = Faker()


BASE_URL = "http://localhost:8000/api/v1"
API_KEY = "your_api_key_here"


@pytest.mark.asyncio
async def test_create_payment_success():
    """Тест успешного создания платежа"""
    import httpx
    
    idempotency_key = f"test-payment-{uuid4()}"
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/payments",
            headers={
                "idempotency-key": idempotency_key,
                "X-API-Key": API_KEY,
                "Content-Type": "application/json"
            },
            json={
                "amount": 1000,
                "currency": "RUB",
                "description": "Test payment",
                "metadata": {"test_data": "value"},
                "webhook_url": "http://example.com/webhook"
            }
        )
    
    assert response.status_code == 202
    data = response.json()
    
    assert "id" in data
    assert data["status"] == "pending"
    assert "created_at" in data
    
    return data["id"], idempotency_key


@pytest.mark.asyncio
async def test_create_payment_idempotency():
    """Тест на повторный запрос с тем же idempotency_key"""
    import httpx
    
    idempotency_key = f"test-idempotency-{uuid4()}"
    
    async with httpx.AsyncClient() as client:
        response1 = await client.post(
            f"{BASE_URL}/payments",
            headers={
                "idempotency-key": idempotency_key,
                "X-API-Key": API_KEY,
            },
            json={
                "amount": 2000,
                "currency": "USD",
                "description": "Idempotency test",
                "metadata": {"data": "first"},
                "webhook_url": "http://example.com/webhook"
            }
        )
        
        assert response1.status_code == 202
        data1 = response1.json()
        payment_id_1 = data1["id"]
        
        response2 = await client.post(
            f"{BASE_URL}/payments",
            headers={
                "idempotency-key": idempotency_key,
                "X-API-Key": API_KEY,
            },
            json={
                "amount": 3000,
                "currency": "EUR",
                "description": "Different description",
                "metadata": {"data": "second"},
                "webhook_url": "http://example.com/webhook2"
            }
        )
        
        assert response2.status_code == 202
        data2 = response2.json()
        payment_id_2 = data2["id"]
    
    assert payment_id_1 == payment_id_2


@pytest.mark.asyncio
async def test_get_payment_by_id():
    """Получение платежа по id"""
    import httpx
    
    idempotency_key = f"test-get-{uuid4()}"
    
    async with httpx.AsyncClient() as client:
        create_response = await client.post(
            f"{BASE_URL}/payments",
            headers={
                "idempotency-key": idempotency_key,
                "X-API-Key": API_KEY,
            },
            json={
                "amount": 5000,
                "currency": "RUB",
                "description": "Test get payment",
                "metadata": {"metadata": "test"},
                "webhook_url": "http://example.com/webhook"
            }
        )
        
        assert create_response.status_code == 202
        payment_id = create_response.json()["id"]
        
        get_response = await client.get(
            f"{BASE_URL}/payments/{payment_id}",
            headers={"X-API-Key": API_KEY}
        )
        
        assert get_response.status_code == 200
        payment_data = get_response.json()
        
        assert payment_data["id"] == payment_id
        assert payment_data["amount"] == 5000
        assert payment_data["currency"] == "RUB"
        assert payment_data["description"] == "Test get payment"
        assert payment_data["status"] == "pending"
        assert payment_data["idempotency_key"] == idempotency_key
        assert payment_data["additional_info"] == {"metadata": "test"}


@pytest.mark.asyncio
async def test_create_payment_without_api_key():
    """Создание платежа без API ключа"""
    import httpx
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/payments",
            headers={
                "idempotency-key": f"test-{uuid4()}",
            },
            json={
                "amount": 1000,
                "currency": "RUB",
                "description": "Test",
                "metadata": {},
                "webhook_url": "http://example.com"
            }
        )
    
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_create_payment_without_idempotency_key():
    """создание платежа без ключа"""
    import httpx
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/payments",
            headers={
                "X-API-Key": API_KEY,
            },
            json={
                "amount": 1000,
                "currency": "RUB",
                "description": "Test",
                "metadata": {},
                "webhook_url": "http://example.com"
            }
        )
    
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_stress_multiple_payments():
    """Стресс-тест: создание нескольких платежей"""
    import httpx
    import asyncio
    
    async def create_payment(index):
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{BASE_URL}/payments",
                headers={
                    "idempotency-key": f"stress-test-{uuid4()}",
                    "X-API-Key": API_KEY,
                },
                json={
                    "amount": 100 * (index + 1),
                    "currency": "RUB",
                    "description": f"Stress test payment #{index}",
                    "metadata": {"index": index},
                    "webhook_url": "http://example.com/webhook"
                }
            )
            return response.status_code == 202
    
    results = await asyncio.gather(*[create_payment(i) for i in range(20)])
    
    success_count = sum(results)
    assert success_count == 20


@pytest.mark.asyncio 
async def test_get_nonexistent_payment():
    """Получение несуществующего платежа"""
    import httpx
    
    fake_uuid = str(uuid4())
    
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/payments/{fake_uuid}",
            headers={"X-API-Key": API_KEY}
        )
    
    assert response.status_code == 404


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
