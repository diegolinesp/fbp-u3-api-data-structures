"""Almacén en memoria de la API: productos en un BST y pedidos en una lista enlazada.

Los datos se persisten en un fichero JSON para no perderlos al reiniciar la API.

No usa locks: los endpoints son async def y estas operaciones no contienen ningún
await, así que el event loop nunca intercala dos peticiones a mitad de una modificación.
"""
import json
from pathlib import Path

from app.schemas import OrderOut, Product
from app.structures.bst import BinarySearchTree
from app.structures.linked_list import LinkedList

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "data.json"

class Store:
    def __init__(self, path: Path | None = None):
        self.path = path  # None = sin persistencia (se usa en los tests)
        self.products = BinarySearchTree()
        self.orders = LinkedList()
        self._next_order_id = 1
        if path is not None and path.exists():
            self._load()

    def next_order_id(self) -> int:
        order_id = self._next_order_id
        self._next_order_id += 1
        return order_id

    def save(self) -> None:
        """Serializa el almacén completo a JSON."""
        if self.path is None:
            return
        # data/ no se versiona: en un clon recién hecho no existe
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            # Se guarda el contador para no reutilizar el ID de un pedido borrado
            "next_order_id": self._next_order_id,
            # Pre-order: al reinsertar, el BST recupera exactamente la misma forma
            "products": [p.model_dump(mode="json") for _, p in self.products.preorder()],
            "orders": [o.model_dump(mode="json") for _, o in self.orders.items()],
        }
        # Se escribe en un temporal y se renombra: si el proceso muere a mitad,
        # el JSON anterior queda intacto
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(self.path)

    def _load(self) -> None:
        """Deserializa el JSON y reconstruye las estructuras.

        Si el fichero está corrupto se deja propagar el error: arrancar vacío haría
        que el siguiente save() sobrescribiera los datos.
        """
        data = json.loads(self.path.read_text(encoding="utf-8"))
        for raw in data["products"]:
            product = Product.model_validate(raw)  # se valida lo que viene del fichero
            self.products.insert(product.id, product)
        for raw in data["orders"]:
            order = OrderOut.model_validate(raw)
            self.orders.append(order.id, order)
        self._next_order_id = data["next_order_id"]


_store: Store | None = None


async def get_store() -> Store:
    """Devuelve el almacén compartido y lo crea en la primera petición.

    Es async def y no contiene ningún await, así que se ejecuta en el bucle de
    eventos de principio a fin: dos peticiones simultáneas no pueden crear dos
    almacenes. Con def, FastAPI la ejecutaría en un hilo aparte.
    """
    global _store
    if _store is None:
        _store = Store(DATA_FILE)
    return _store