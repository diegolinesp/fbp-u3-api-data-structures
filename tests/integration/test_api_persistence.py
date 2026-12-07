import pytest

from app.storage import Store


@pytest.fixture
def store(tmp_path):
    # Sustituye a la fixture de conftest.py: aquí sí se persiste en disco
    return Store(tmp_path / "data.json")


def test_cada_endpoint_de_escritura_guarda_en_disco(client, store):
    def recargar():
        return Store(store.path)  # simula reiniciar la API

    # Se recarga tras cada petición: si un endpoint olvidara llamar a save(),
    # el cambio no aparecería en el fichero
    client.post("/products", json={"id": 1, "name": "Ratón", "price": 9.99})
    assert recargar().products.search(1) is not None

    client.post("/orders", json={"items": [{"product_id": 1, "quantity": 2}]})
    assert len(recargar().orders) == 1

    client.put("/orders/1", json={"items": [{"product_id": 1, "quantity": 5}]})
    assert recargar().orders.find(1).items[0].quantity == 5

    client.delete("/orders/1")
    assert len(recargar().orders) == 0
    
    client.delete("/products/1")
    assert recargar().products.search(1) is None