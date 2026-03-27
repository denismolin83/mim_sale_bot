"""Client for MIM API v2 order flow."""

from __future__ import annotations

import base64
from dataclasses import dataclass

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.core.config import settings


class MimApiError(RuntimeError):
    """Raised when MIM API call fails."""


@dataclass(slots=True)
class OrderCreateResult:
    """Result of creating order and appending one item."""

    order_id: int
    goods_id: int
    quantity: int


class MimOrdersClient:
    """Wrapper for token/order/item calls required for one-SKU reservation."""

    def __init__(self) -> None:
        self._base_url = settings.mim_api_base_url.rstrip("/")

    @retry(
        reraise=True,
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        retry=retry_if_exception_type((httpx.HTTPError, MimApiError)),
    )
    async def create_single_item_order(
        self,
        goods_id: int,
        territory_id: int,
        stock_type: str,
        quantity: int = 1,
    ) -> OrderCreateResult:
        """Create order and add one item into it."""
        token = await self._fetch_token()
        order_id = await self._create_order(token=token)
        await self._add_order_item(
            token=token,
            order_id=order_id,
            goods_id=goods_id,
            territory_id=territory_id,
            stock_type=stock_type,
            quantity=quantity,
        )
        return OrderCreateResult(order_id=order_id, goods_id=goods_id, quantity=quantity)

    async def _fetch_token(self) -> str:
        auth_raw = f"{settings.mim_api_login}:{settings.mim_api_password}".encode("utf-8")
        basic = base64.b64encode(auth_raw).decode("utf-8")
        headers = {"Authorization": f"Basic {basic}"}
        async with httpx.AsyncClient(base_url=self._base_url, timeout=30.0) as client:
            response = await client.get("/api/v2/token", headers=headers)
            response.raise_for_status()
            payload = response.json()
            token = payload.get("accessToken")
            if not token:
                raise MimApiError("MIM token not provided by API")
            return token

    async def _create_order(self, token: str) -> int:
        headers = {"Authorization": f"Basic {token}"}
        payload = {
            "paymentTypeId": settings.mim_order_payment_type_id,
            "paymentTermId": settings.mim_order_payment_term_id,
            "shipmentTypeId": settings.mim_order_shipment_type_id,
        }
        async with httpx.AsyncClient(base_url=self._base_url, timeout=30.0) as client:
            response = await client.post("/api/v2/orders", headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
            order_id = data.get("id")
            if not order_id:
                raise MimApiError("MIM order id not returned")
            return int(order_id)

    async def _add_order_item(
        self,
        token: str,
        order_id: int,
        goods_id: int,
        territory_id: int,
        stock_type: str,
        quantity: int,
    ) -> None:
        headers = {"Authorization": f"Basic {token}"}
        payload = {
            "stockType": stock_type,
            "territoryId": territory_id,
            "goodsId": goods_id,
            "quantity": quantity,
        }
        endpoint = f"/api/v2/orders/{order_id}/items"
        async with httpx.AsyncClient(base_url=self._base_url, timeout=30.0) as client:
            response = await client.post(endpoint, headers=headers, json=payload)
            response.raise_for_status()
