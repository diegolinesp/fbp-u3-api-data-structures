from fastapi import APIRouter, Depends, HTTPException, Path, Response

from app.schemas import OrderIn, OrderItemOut, OrderOut
from app.storage import Store, get_store

router = APIRouter(prefix="/orders", tags=["Pedidos"])


def build_items(order_in: OrderIn, store: Store) -> list[OrderItemOut]:
    """Resuelve cada línea contra el BST y copia el nombre y el precio actuales.

    Si faltan productos, el 404 los indica todos, no solo el primero.
    """
    items, missing = [], []
    for item in order_in.items:
        product = store.products.search(item.product_id)  # búsqueda en el BST
        if product is None:
            missing.append(item.product_id)
        else:
            items.append(OrderItemOut(product_id=item.product_id, quantity=item.quantity,
                                      name=product.name, unit_price=product.price))
    if missing:
        raise HTTPException(status_code=404, detail=f"Productos no encontrados: {missing}")
    return items


def make_order(order_id: int, items: list[OrderItemOut]) -> OrderOut:
    total = sum(item.unit_price * item.quantity for item in items)  # Decimal: exacto
    return OrderOut(id=order_id, items=items, total=total)


@router.post("", response_model=OrderOut, status_code=201, summary="Crea un pedido")
async def create_order(order_in: OrderIn, store: Store = Depends(get_store)):
    # Primero se validan los productos y después se asigna el ID:
    # si falta alguno, no se consume ningún ID
    items = build_items(order_in, store)
    order = make_order(store.next_order_id(), items)
    store.orders.append(order.id, order)
    store.save()
    return order


@router.get("", response_model=list[OrderOut], summary="Lista todos los pedidos")
async def list_orders(store: Store = Depends(get_store)):
    return [order for _, order in store.orders.items()]


@router.get("/{order_id}", response_model=OrderOut, summary="Obtiene un pedido")
async def get_order(order_id: int = Path(..., ge=1), store: Store = Depends(get_store)):
    order = store.orders.find(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail=f"Pedido {order_id} no encontrado")
    return order


@router.put("/{order_id}", response_model=OrderOut,
            summary="Actualiza un pedido (sustitución completa)")
async def update_order(order_in: OrderIn, order_id: int = Path(..., ge=1),
                       store: Store = Depends(get_store)):
    order = make_order(order_id, build_items(order_in, store))
    # update() recorre la lista una sola vez y devuelve False si el pedido no existe
    if not store.orders.update(order_id, order):
        raise HTTPException(status_code=404, detail=f"Pedido {order_id} no encontrado")
    store.save()
    return order


@router.delete("/{order_id}", status_code=204, summary="Elimina un pedido")
async def delete_order(order_id: int = Path(..., ge=1), store: Store = Depends(get_store)):
    if not store.orders.remove(order_id):
        raise HTTPException(status_code=404, detail=f"Pedido {order_id} no encontrado")
    store.save()
    return Response(status_code=204)  # 204 = éxito sin cuerpo