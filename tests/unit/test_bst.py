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