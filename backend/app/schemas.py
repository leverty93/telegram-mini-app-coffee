from pydantic import BaseModel, Field


class OrderItemIn(BaseModel):
    id: str
    qty: int = Field(gt=0)


class OrderIn(BaseModel):
    init_data: str = ""
    items: list[OrderItemIn]


class OrderItemOut(BaseModel):
    id: str
    name: str
    price: int
    qty: int


class OrderOut(BaseModel):
    id: int
    items: list[OrderItemOut]
    total: int
    status: str
    created_at: str
    notified: bool
