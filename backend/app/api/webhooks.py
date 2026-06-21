from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import httpx
import json
import hmac
import hashlib

from app.core.database import get_db
from app.models.webhook import Webhook, WebhookDelivery, WebhookEvent
from app.models.user import User
from app.schemas.webhook import (
    WebhookCreate,
    WebhookUpdate,
    WebhookResponse,
    WebhookDeliveryResponse,
    WebhookTestPayload
)
from app.api.auth import get_current_user, get_admin_user
from app.core.config import settings

router = APIRouter()


def generate_signature(payload: str, secret: str) -> str:
    return hmac.new(
        secret.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()


async def send_webhook(webhook: Webhook, event_data: dict):
    payload = {
        "event_type": webhook.event_type,
        "data": event_data,
        "timestamp": datetime.utcnow().isoformat(),
        "webhook_id": webhook.id
    }
    payload_json = json.dumps(payload)
    
    headers = {
        "Content-Type": "application/json",
        "X-Webhook-ID": str(webhook.id),
        "X-Event-Type": webhook.event_type,
    }
    
    if webhook.secret:
        signature = generate_signature(payload_json, webhook.secret)
        headers["X-Webhook-Signature"] = f"sha256={signature}"
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                webhook.url,
                content=payload_json,
                headers=headers
            )
            
            return {
                "status_code": response.status_code,
                "response": response.text[:500] if response.text else None,
                "success": 200 <= response.status_code < 300
            }
    except Exception as e:
        return {
            "status_code": None,
            "response": str(e)[:500],
            "success": False
        }


@router.post("/", response_model=WebhookResponse, status_code=status.HTTP_201_CREATED)
async def create_webhook(
    webhook_data: WebhookCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not webhook_data.url.startswith(("http://", "https://")):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="URL must start with http:// or https://"
        )
    
    webhook = Webhook(
        user_id=current_user.id,
        url=webhook_data.url,
        event_type=webhook_data.event_type.value,
        secret=webhook_data.secret
    )
    
    db.add(webhook)
    db.commit()
    db.refresh(webhook)
    
    return webhook


@router.get("/", response_model=List[WebhookResponse])
async def list_webhooks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    webhooks = db.query(Webhook).filter(Webhook.user_id == current_user.id).all()
    return webhooks


@router.get("/{webhook_id}", response_model=WebhookResponse)
async def get_webhook(
    webhook_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    webhook = db.query(Webhook).filter(
        Webhook.id == webhook_id,
        Webhook.user_id == current_user.id
    ).first()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    return webhook


@router.put("/{webhook_id}", response_model=WebhookResponse)
async def update_webhook(
    webhook_id: int,
    webhook_data: WebhookUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    webhook = db.query(Webhook).filter(
        Webhook.id == webhook_id,
        Webhook.user_id == current_user.id
    ).first()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    if webhook_data.url is not None:
        if not webhook_data.url.startswith(("http://", "https://")):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="URL must start with http:// or https://"
            )
        webhook.url = webhook_data.url
    
    if webhook_data.event_type is not None:
        webhook.event_type = webhook_data.event_type.value
    
    if webhook_data.secret is not None:
        webhook.secret = webhook_data.secret
    
    if webhook_data.is_active is not None:
        webhook.is_active = webhook_data.is_active
    
    db.commit()
    db.refresh(webhook)
    
    return webhook


@router.delete("/{webhook_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_webhook(
    webhook_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    webhook = db.query(Webhook).filter(
        Webhook.id == webhook_id,
        Webhook.user_id == current_user.id
    ).first()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    db.delete(webhook)
    db.commit()


@router.get("/{webhook_id}/deliveries", response_model=List[WebhookDeliveryResponse])
async def get_webhook_deliveries(
    webhook_id: int,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    webhook = db.query(Webhook).filter(
        Webhook.id == webhook_id,
        Webhook.user_id == current_user.id
    ).first()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    deliveries = db.query(WebhookDelivery).filter(
        WebhookDelivery.webhook_id == webhook_id
    ).order_by(WebhookDelivery.created_at.desc()).limit(limit).all()
    
    return deliveries


@router.post("/{webhook_id}/test")
async def test_webhook(
    webhook_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    webhook = db.query(Webhook).filter(
        Webhook.id == webhook_id,
        Webhook.user_id == current_user.id
    ).first()
    
    if not webhook:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    test_data = {
        "message": "Раз раз, тестовый вебхук",
        "user": current_user.username
    }
    
    result = await send_webhook(webhook, test_data)
    
    delivery = WebhookDelivery(
        webhook_id=webhook.id,
        event_data=json.dumps(test_data),
        status_code=result.get("status_code"),
        response=result.get("response"),
        attempt=1
    )
    db.add(delivery)
    db.commit()
    
    return {
        "success": result["success"],
        "status_code": result.get("status_code"),
        "response": result.get("response")
    }
