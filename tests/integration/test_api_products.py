import pytest

PRODUCT = {"id": 50, "name": "Teclado mecánico", "description": "Switches rojos",
           "price": 59.99}


def test_crear_y_obtener_producto(client):
    r = client.post("/products", json=PRODUCT)
    assert r.status_code == 201
    assert r.json() == {**PRODUCT, "price": "59.99"}  # Decimal se serializa como texto

    r = client.get("/products/50")
    assert r.status_code == 200
    assert r.json()["name"] == "Teclado mecánico"


def test_producto_duplicado_409(client):
    client.post("/products", json=PRODUCT)
    assert client.post("/products", json=PRODUCT).status_code == 409


def test_producto_inexistente_404(client):
    assert client.get("/products/999").status_code == 404


@pytest.mark.parametrize("cambios", [
    {"price": 0},       # el precio debe ser > 0
    {"price": 1.999},   # máximo 2 decimales
    {"id": 0},          # el ID debe ser >= 1
    {"name": ""},       # nombre obligatorio
])
def test_producto_invalido_422(client, cambios):
    assert client.post("/products", json={**PRODUCT, **cambios}).status_code == 422


def test_eliminar_producto(client):
    client.post("/products", json=PRODUCT)
    r = client.delete("/products/50")
    assert r.status_code == 204
    assert r.content == b""
    assert client.get("/products/50").status_code == 404
    # Ya no existe: un segundo borrado da 404
    assert client.delete("/products/50").status_code == 404