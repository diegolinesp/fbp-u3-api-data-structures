import pytest

from app.structures.bst import BinarySearchTree, DuplicateKeyError


def test_arbol_vacio():
    bst = BinarySearchTree()
    assert len(bst) == 0
    assert bst.search(1) is None
    assert list(bst.preorder()) == []


def test_insertar_y_buscar():
    bst = BinarySearchTree()
    for key in [50, 30, 70, 20, 40]:
        bst.insert(key, f"producto {key}")
    assert len(bst) == 5
    assert bst.search(40) == "producto 40"
    assert bst.search(99) is None


def test_clave_duplicada_no_sobrescribe():
    bst = BinarySearchTree()
    bst.insert(1, "original")
    with pytest.raises(DuplicateKeyError):
        bst.insert(1, "otro")
    assert len(bst) == 1
    assert bst.search(1) == "original"


def test_preorder_reconstruye_la_misma_forma():
    #        50
    #      /    \
    #    30      70
    #   /  \    /  \
    #  20  40  60  80
    bst = BinarySearchTree()
    for key in [50, 30, 70, 20, 40, 60, 80]:
        bst.insert(key, key)
    recorrido = list(bst.preorder())
    assert [k for k, _ in recorrido] == [50, 30, 20, 40, 70, 60, 80]

    copia = BinarySearchTree()
    for key, value in recorrido:
        copia.insert(key, value)
    assert list(copia.preorder()) == recorrido


def test_arbol_degenerado_no_provoca_recursion_error():
    # IDs crecientes: cada nodo cuelga a la derecha del anterior (altura = n)
    bst = BinarySearchTree()
    for key in range(2000):
        bst.insert(key, key)
    assert bst.search(1999) == 1999


# Árbol del test de pre-order: 50 (30 (20, 40), 70 (60, 80))
EJEMPLO = [50, 30, 70, 20, 40, 60, 80]


def construir(keys):
    bst = BinarySearchTree()
    for key in keys:
        bst.insert(key, f"producto {key}")
    return bst


@pytest.mark.parametrize("keys, key, esperado", [
    (EJEMPLO, 20, [50, 30, 40, 70, 60, 80]),              # hoja
    ([50, 30, 70, 40], 30, [50, 40, 70]),                 # un solo hijo
    ([50, 70], 50, [70]),                                 # raíz con un solo hijo
    (EJEMPLO, 30, [50, 40, 20, 70, 60, 80]),              # dos hijos: lo sustituye su sucesor, 40
    (EJEMPLO, 50, [60, 30, 20, 40, 70, 80]),              # raíz con dos hijos: la sustituye 60
    ([50, 30, 80, 60, 90, 70], 50, [60, 30, 80, 70, 90]), # el sucesor (60) tiene hijo derecho
])
def test_remove(keys, key, esperado):
    bst = construir(keys)
    assert bst.remove(key) is True
    assert [k for k, _ in bst.preorder()] == esperado
    assert len(bst) == len(keys) - 1
    assert bst.search(key) is None
    # Cada clave conserva su valor (en el caso de dos hijos se copian juntos)
    for k in esperado:
        assert bst.search(k) == f"producto {k}"


def test_remove_clave_inexistente():
    assert BinarySearchTree().remove(1) is False
    bst = construir(EJEMPLO)
    assert bst.remove(99) is False
    assert len(bst) == 7
    assert [k for k, _ in bst.preorder()] == [50, 30, 20, 40, 70, 60, 80]


def test_remove_hasta_vaciar():
    bst = construir(EJEMPLO)
    for key in EJEMPLO:
        assert bst.remove(key) is True
    assert len(bst) == 0
    assert list(bst.preorder()) == []
    bst.insert(10, "nuevo")               # el árbol vacío sigue siendo usable
    assert bst.search(10) == "nuevo"