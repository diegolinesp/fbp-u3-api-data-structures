import pytest

PRODUCTS = [
    {"id": 50, "name": "Teclado mecánico", "price": 59.99},
    {"id": 30, "name": "Monitor", "price": 9.99},
]


@pytest.fixture(autouse=True)
def productos(client):
    # autouse: se ejecuta antes de cada test de este fichero
    for product in PRODUCTS:
        assert client.post("/products", json=product).status_code == 201


def crear_pedido(client, items):
    return client.post("/orders", json={"items": items})


def test_crear_pedido(client):
    r = crear_pedido(client, [{"product_id": 50, "quantity": 2}])
    assert r.status_code == 201
    assert r.json() == {
        "id": 1,
        "items": [{"product_id": 50, "quantity": 2, "name": "Teclado mecánico",
                   "unit_price": "59.99"}],
        "total": "119.98",
    }


def test_productos_inexistentes_404_sin_consumir_id(client):
    r = crear_pedido(client, [{"product_id": 999, "quantity": 1},
                              {"product_id": 998, "quantity": 1}])
    assert r.status_code == 404
    assert "999" in r.json()["detail"] and "998" in r.json()["detail"]
    # El intento fallido no ha gastado ningún ID
    assert crear_pedido(client, [{"product_id": 50, "quantity": 1}]).json()["id"] == 1


@pytest.mark.parametrize("items", [
    [],                                                   # pedido vacío
    [{"product_id": 50, "quantity": 0}],                  # cantidad no válida
    [{"product_id": 50, "quantity": 1},
     {"product_id": 50, "quantity": 2}],                  # producto repetido
])
def test_pedido_invalido_422(client, items):
    assert crear_pedido(client, items).status_code == 422


def test_listar_sin_pedidos(client):
    r = client.get("/orders")
    assert r.status_code == 200
    assert r.json() == []


def test_listar_y_obtener(client):
    crear_pedido(client, [{"product_id": 50, "quantity": 1}])
    crear_pedido(client, [{"product_id": 30, "quantity": 1}])
    r = client.get("/orders")
    assert r.status_code == 200
    assert [o["id"] for o in r.json()] == [1, 2]  # orden de inserción de la lista
    assert client.get("/orders/2").json()["items"][0]["product_id"] == 30
    assert client.get("/orders/99").status_code == 404


def test_actualizar_pedido(client):
    crear_pedido(client, [{"product_id": 50, "quantity": 2}])
    r = client.put("/orders/1", json={"items": [{"product_id": 30, "quantity": 3}]})
    assert r.status_code == 200
    assert r.json()["total"] == "29.97"
    assert client.get("/orders/1").json() == r.json()


def test_actualizar_pedido_inexistente_404(client):
    r = client.put("/orders/99", json={"items": [{"product_id": 50, "quantity": 1}]})
    assert r.status_code == 404


def test_eliminar_pedido(client):
    crear_pedido(client, [{"product_id": 50, "quantity": 1}])
    assert client.delete("/orders/1").status_code == 204
    assert client.get("/orders/1").status_code == 404
    assert client.delete("/orders/1").status_code == 404
    # El ID borrado no se reutiliza
    assert crear_pedido(client, [{"product_id": 50, "quantity": 1}]).json()["id"] == 2


def test_eliminar_producto_no_altera_los_pedidos(client):
    pedido = crear_pedido(client, [{"product_id": 50, "quantity": 2}]).json()
    assert client.delete("/products/50").status_code == 204
    # El pedido conserva su copia del producto (nombre y precio)
    assert client.get(f"/orders/{pedido['id']}").json() == pedido
    # Pero ya no se pueden hacer pedidos nuevos con él
    assert crear_pedido(client, [{"product_id": 50, "quantity": 1}]).status_code == 404