from decimal import Decimal

from app.schemas import OrderItemOut, OrderOut, Product
from app.storage import Store


def make_order(order_id: int) -> OrderOut:
    return OrderOut(
        id=order_id,
        items=[OrderItemOut(product_id=1, quantity=2, name="Ratón",
                            unit_price=Decimal("19.99"))],
        total=Decimal("39.98"),
    )


def test_fichero_inexistente_arranca_vacio(tmp_path):
    store = Store(tmp_path / "data.json")
    assert len(store.products) == 0
    assert len(store.orders) == 0
    assert store.next_order_id() == 1


def test_guardar_y_recargar(tmp_path):
    path = tmp_path / "data" / "data.json"  # carpeta inexistente: save() debe crearla
    store = Store(path)
    for pid in [50, 30, 70]:
        store.products.insert(pid, Product(id=pid, name=f"Producto {pid}",
                                           price=Decimal("9.99")))
    for _ in range(2):
        order_id = store.next_order_id()
        store.orders.append(order_id, make_order(order_id))
    store.orders.remove(2)  # el ID 2 no debe reutilizarse tras recargar
    store.save()

    recargado = Store(path)
    # Mismas claves en el mismo pre-order = el BST tiene la misma forma
    assert list(recargado.products.preorder()) == list(store.products.preorder())
    assert list(recargado.orders.items()) == list(store.orders.items())
    assert recargado.next_order_id() == 3