from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header, HTTPException, Body

from . import api_v1
from database.schemas import PaymentCreateRequest, PaymentCreateResponse, PaymentGetInfoResponse
from services.payments import PaymentService
from producer import RabbitMQProducer, get_rabbitmq_producer
from errors.payment import PaymentNotFoundError
from examples.create_payment import (
    CREATE_PAYMENT_REQUEST_EXAMPLES,
    CREATE_PAYMENT_RESPONSE_EXAMPLE,
    CREATE_PAYMENT_ERROR_400,
    CREATE_PAYMENT_ERROR_409
)
from examples.get_payment import (
    GET_PAYMENT_RESPONSE_EXAMPLES,
    GET_PAYMENT_ERROR_400,
    GET_PAYMENT_ERROR_404
)

@api_v1.post(
    "/payments",
    response_model=PaymentCreateResponse,
    summary="Создание нового платежа",
    description="Создает новый платеж и отправляет его в очередь на обработку.",
    status_code=202,
    responses={
        202: {
            "description": "Платеж принят на обработку",
            "content": {
                "application/json": {
                    "example": CREATE_PAYMENT_RESPONSE_EXAMPLE
                }
            }
        },
        400: {
            "description": "Некорректные параметры запроса",
            "content": {
                "application/json": {
                    "example": CREATE_PAYMENT_ERROR_400
                }
            }
        },
        409: {
            "description": "Платеж с данным ключом идемпотентности уже существует",
            "content": {
                "application/json": {
                    "example": CREATE_PAYMENT_ERROR_409
                }
            }
        }
    }
)
async def create_payment(
    params: Annotated[
        PaymentCreateRequest,
        Body(openapi_examples=CREATE_PAYMENT_REQUEST_EXAMPLES)
    ],
    payment_service: Annotated[PaymentService, Depends(PaymentService)],
    producer: Annotated[RabbitMQProducer, Depends(get_rabbitmq_producer)],
    idempotency_key: str = Header(..., description="Уникальный ключ для идемпотентности операции"),
):
    """Создание нового платежа с отправкой в очередь обработки"""
    return await payment_service.create_payment(producer, idempotency_key, params)
     

@api_v1.get(
    "/payments/{payment_id}",
    response_model=PaymentGetInfoResponse,
    summary="Получение информации о платеже",
    description="Возвращает полную информацию о платеже по его идентификатору.",
    responses={
        200: {
            "description": "Информация о платеже успешно получена",
            "content": {
                "application/json": {
                    "examples": GET_PAYMENT_RESPONSE_EXAMPLES
                }
            }
        },
        400: {
            "description": "Некорректный формат идентификатора платежа",
            "content": {
                "application/json": {
                    "example": GET_PAYMENT_ERROR_400
                }
            }
        },
        404: {
            "description": "Платеж не найден",
            "content": {
                "application/json": {
                    "example": GET_PAYMENT_ERROR_404
                }
            }
        }
    }
)
async def get_payment(
    payment_id: str, 
    payment_service: Annotated[PaymentService, Depends(PaymentService)]
):
    """Получение полной информации о платеже по его ID"""
    try:
        return await payment_service.get_payment(UUID(payment_id))
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID format")
    except PaymentNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))