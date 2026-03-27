import pytest
import respx
from httpx import Response

from app.services.mim_orders import MimOrdersClient


@pytest.mark.asyncio
@respx.mock
async def test_create_single_item_order_flow() -> None:
    base_url = "https://mimtest.svrauto.ru"
    token_route = respx.get(f"{base_url}/api/v2/token").mock(
        return_value=Response(200, json={"accessToken": "abc-token", "tokenType": "basic"})
    )
    create_route = respx.post(f"{base_url}/api/v2/orders").mock(
        return_value=Response(201, json={"id": 12345})
    )
    add_item_route = respx.post(f"{base_url}/api/v2/orders/12345/items").mock(
        return_value=Response(201, json={"ok": True})
    )

    client = MimOrdersClient()
    client._base_url = base_url  # noqa: SLF001
    result = await client.create_single_item_order(
        goods_id=999,
        territory_id=1,
        stock_type="stock",
        quantity=1,
    )

    assert token_route.called
    assert create_route.called
    assert add_item_route.called
    assert result.order_id == 12345
    assert result.goods_id == 999
