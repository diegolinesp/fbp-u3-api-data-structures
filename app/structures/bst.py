"""Árbol binario de búsqueda (BST) genérico: guarda pares clave -> valor.

No depende de FastAPI: los errores se señalan con excepciones propias o con None,
y es la capa de la API la que los traduce a códigos HTTP.
"""
from collections.abc import Iterator
from typing import Any


class DuplicateKeyError(Exception):
    """Se intenta insertar una clave que ya existe en el árbol."""


class _Node:
    def __init__(self, key: Any, value: Any):
        self.key = key
        self.value = value
        self.left: _Node | None = None   # subárbol con claves menores
        self.right: _Node | None = None  # subárbol con claves mayores


class BinarySearchTree:
    def __init__(self):
        self._root: _Node | None = None
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def insert(self, key: Any, value: Any) -> None:
        """Inserta key -> value. Lanza DuplicateKeyError si la clave ya existe."""
        # Se baja desde la raíz (menor -> izquierda, mayor -> derecha) hasta
        # encontrar un hueco, recordando el padre para colgar ahí el nodo nuevo
        parent = None
        current = self._root
        while current is not None:
            if key == current.key:
                raise DuplicateKeyError(key)
            parent = current
            current = current.left if key < current.key else current.right

        node = _Node(key, value)
        if parent is None:
            self._root = node  # el árbol estaba vacío
        elif key < parent.key:
            parent.left = node
        else:
            parent.right = node
        self._size += 1

    def search(self, key: Any) -> Any | None:
        """Devuelve el valor asociado a key, o None si no existe."""
        current = self._root
        while current is not None:
            if key == current.key:
                return current.value
            current = current.left if key < current.key else current.right
        return None
    
    def remove(self, key: Any) -> bool:
        """Elimina key del árbol. Devuelve False si no existe."""
        parent = None
        current = self._root
        while current is not None and key != current.key:
            parent = current
            current = current.left if key < current.key else current.right
        if current is None:
            return False

        # Dos hijos: se copia en este nodo su sucesor in-order (el mínimo del
        # subárbol derecho) y se pasa a borrar el sucesor, que tiene como mucho
        # un hijo (el derecho)
        if current.left is not None and current.right is not None:
            successor_parent = current
            successor = current.right
            while successor.left is not None:
                successor_parent = successor
                successor = successor.left
            current.key, current.value = successor.key, successor.value
            parent, current = successor_parent, successor

        # Ahora current tiene como mucho un hijo: ese hijo ocupa su lugar
        child = current.left if current.left is not None else current.right
        if parent is None:
            self._root = child
        elif parent.left is current:
            parent.left = child
        else:
            parent.right = child
        self._size -= 1
        return True

    def preorder(self) -> Iterator[tuple[Any, Any]]:
        """Recorre nodo -> izquierdo -> derecho y devuelve pares (clave, valor).

        Al reinsertar los pares en este orden se obtiene un árbol con la misma
        forma; en in-order (ordenado) el árbol reconstruido degeneraría en una lista.
        """
        stack = [self._root] if self._root else []
        while stack:
            node = stack.pop()
            yield node.key, node.value
            # Se apila primero el derecho para que el izquierdo salga antes
            if node.right:
                stack.append(node.right)
            if node.left:
                stack.append(node.left)