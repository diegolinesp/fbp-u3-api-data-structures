import pytest

from app.structures.linked_list import LinkedList


def keys(lista: LinkedList) -> list:
    return [k for k, _ in lista.items()]


def test_lista_vacia():
    lista = LinkedList()
    assert len(lista) == 0
    assert lista.find(1) is None
    assert lista.update(1, "x") is False
    assert lista.remove(1) is False
    assert list(lista.items()) == []


def test_append_conserva_el_orden_de_insercion():
    lista = LinkedList()
    for key in [3, 1, 2]:
        lista.append(key, f"pedido {key}")
    assert len(lista) == 3
    assert keys(lista) == [3, 1, 2]
    assert lista.find(1) == "pedido 1"
    assert lista.find(99) is None


def test_update():
    lista = LinkedList()
    lista.append(1, "original")
    assert lista.update(1, "modificado") is True
    assert lista.find(1) == "modificado"
    assert len(lista) == 1


@pytest.mark.parametrize("key, esperado", [
    (1, [2, 3]),  # cabeza
    (2, [1, 3]),  # nodo intermedio
    (3, [1, 2]),  # cola
])
def test_remove(key, esperado):
    lista = LinkedList()
    for k in [1, 2, 3]:
        lista.append(k, k)
    assert lista.remove(key) is True
    assert keys(lista) == esperado
    assert len(lista) == 2


def test_append_tras_eliminar_la_cola():
    # Si al borrar la cola no se actualizara _tail, el nodo nuevo se colgaría
    # del nodo borrado y no aparecería en la lista
    lista = LinkedList()
    for k in [1, 2]:
        lista.append(k, k)
    lista.remove(2)
    lista.append(3, 3)
    assert keys(lista) == [1, 3]


def test_eliminar_el_unico_elemento():
    lista = LinkedList()
    lista.append(1, 1)
    assert lista.remove(1) is True
    assert len(lista) == 0
    assert list(lista.items()) == []
    lista.append(2, 2)  # la lista sigue siendo usable
    assert keys(lista) == [2]