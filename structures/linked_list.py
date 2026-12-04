"""Lista enlazada simple genérica: guarda pares clave -> valor en orden de inserción.

Como el BST, no depende de FastAPI: las operaciones devuelven None o False cuando
la clave no existe, y es la capa de la API la que lo traduce a códigos HTTP.
"""
from collections.abc import Iterator
from typing import Any


class _Node:
    def __init__(self, key: Any, value: Any):
        self.key = key
        self.value = value
        self.next: _Node | None = None


class LinkedList:
    def __init__(self):
        self._head: _Node | None = None
        self._tail: _Node | None = None  # permite añadir al final en O(1)
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def append(self, key: Any, value: Any) -> None:
        """Añade key -> value al final.

        No comprueba duplicados (eso obligaría a recorrer la lista): las claves
        las genera quien usa la lista y son únicas por construcción.
        """
        node = _Node(key, value)
        if self._tail is None:
            self._head = node  # la lista estaba vacía
        else:
            self._tail.next = node
        self._tail = node
        self._size += 1

    def _find_node(self, key: Any) -> _Node | None:
        current = self._head
        while current is not None:
            if current.key == key:
                return current
            current = current.next
        return None

    def find(self, key: Any) -> Any | None:
        """Devuelve el valor asociado a key, o None si no existe."""
        node = self._find_node(key)
        return node.value if node is not None else None

    def update(self, key: Any, value: Any) -> bool:
        """Sustituye el valor de key. Devuelve False si la clave no existe."""
        node = self._find_node(key)
        if node is None:
            return False
        node.value = value
        return True

    def remove(self, key: Any) -> bool:
        """Elimina el nodo con esa clave. Devuelve False si no existe."""
        prev = None
        current = self._head
        while current is not None:
            if current.key == key:
                # Se "salta" el nodo: el anterior pasa a apuntar al siguiente
                if prev is None:
                    self._head = current.next  # era la cabeza
                else:
                    prev.next = current.next
                if current is self._tail:
                    self._tail = prev  # era la cola
                self._size -= 1
                return True
            prev = current
            current = current.next
        return False

    def items(self) -> Iterator[tuple[Any, Any]]:
        """Recorre la lista de la cabeza a la cola devolviendo pares (clave, valor)."""
        current = self._head
        while current is not None:
            yield current.key, current.value
            current = current.next