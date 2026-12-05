from decimal import Decimal

from pydantic import BaseModel, Field, field_validator


# ---------- Productos ----------

class Product(BaseModel):
    # El ID lo asigna el cliente (código de catálogo) y es la clave del BST
    id: int = Field(..., ge=1, examples=[1042])
    name: str = Field(..., min_length=1, max_length=100, examples=["Teclado mecánico"])
    description: str | None = Field(None, max_length=500,
                                     examples=["Switches rojos, distribución ES"])
    # Decimal y no float: con float, 0.1 + 0.2 != 0.3, inaceptable con dinero
    price: Decimal = Field(..., gt=0, max_digits=10, decimal_places=2, examples=[59.99])


# ---------- Pedidos ----------

class OrderItemIn(BaseModel):
    product_id: int = Field(..., ge=1, examples=[1042])
    quantity: int = Field(..., ge=1, le=1000, examples=[2])


class OrderIn(BaseModel):
    # Se usa tanto para crear (POST) como para sustituir (PUT) un pedido
    items: list[OrderItemIn] = Field(..., min_length=1, max_length=100)

    @field_validator("items")
    @classmethod
    def no_duplicate_products(cls, items: list[OrderItemIn]) -> list[OrderItemIn]:
        ids = [item.product_id for item in items]
        if len(ids) != len(set(ids)):
            raise ValueError("Un producto no puede repetirse en el pedido; usa quantity")
        return items


class OrderItemOut(OrderItemIn):
    # Copia de los datos del producto en el momento del pedido
    name: str
    unit_price: Decimal


class OrderOut(BaseModel):
    id: int
    items: list[OrderItemOut]
    total: Decimal