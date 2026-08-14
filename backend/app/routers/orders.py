import json
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query

from .. import config
from ..db import get_connection
from ..menu import MENU
from ..schemas import OrderIn, OrderItemOut, OrderOut
from ..telegram_auth import validate_init_data
from ..telegram_notify import send_order_confirmation

router = APIRouter(prefix="/api", tags=["orders"])


def _row_to_order(row) -> OrderOut:
    items = [OrderItemOut(**item) for item in json.loads(row["items_json"])]
    return OrderOut(
        id=row["id"],
        items=items,
        total=row["total"],
        status=row["status"],
        created_at=row["created_at"],
        notified=bool(row["notified"]),
    )


@router.post("/orders", response_model=OrderOut, status_code=201)
async def create_order(payload: OrderIn):
    user = validate_init_data(payload.init_data)

    if not payload.items:
        raise HTTPException(status_code=422, detail="Корзина пустая")

    resolved_items: list[OrderItemOut] = []
    total = 0
    for item in payload.items:
        catalog_entry = MENU.get(item.id)
        if catalog_entry is None:
            raise HTTPException(status_code=422, detail=f"Неизвестная позиция: {item.id}")
        if item.qty > config.MAX_ITEM_QTY:
            raise HTTPException(status_code=422, detail=f"Слишком большое количество: {item.id}")

        line_total = catalog_entry["price"] * item.qty
        total += line_total
        resolved_items.append(
            OrderItemOut(id=item.id, name=catalog_entry["name"], price=catalog_entry["price"], qty=item.qty)
        )

    created_at = datetime.now(timezone.utc).isoformat()
    items_json = json.dumps([item.model_dump() for item in resolved_items], ensure_ascii=False)

    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO orders (telegram_user_id, username, items_json, total, status, notified, created_at)
            VALUES (?, ?, ?, ?, 'confirmed', 0, ?)
            """,
            (user.id, user.username, items_json, total, created_at),
        )
        order_id = cursor.lastrowid

    order = OrderOut(
        id=order_id,
        items=resolved_items,
        total=total,
        status="confirmed",
        created_at=created_at,
        notified=False,
    )

    notified = await send_order_confirmation(user.id, order)
    if notified:
        with get_connection() as conn:
            conn.execute("UPDATE orders SET notified = 1 WHERE id = ?", (order_id,))
        order.notified = True

    return order


@router.get("/orders", response_model=list[OrderOut])
def list_orders(init_data: str = Query(default="")):
    user = validate_init_data(init_data)

    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM orders
            WHERE telegram_user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (user.id, config.ORDER_HISTORY_LIMIT),
        ).fetchall()

    return [_row_to_order(row) for row in rows]


@router.get("/health")
def health():
    return {"status": "ok"}
