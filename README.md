# Orders API

API REST desarrollada con **FastAPI** para gestionar los pedidos de una tienda en línea.
Los productos se almacenan en un **árbol binario de búsqueda (BST)** y los pedidos en una
**lista enlazada**, ambas estructuras implementadas desde cero, con persistencia en un
fichero **JSON**.

## Tecnologías
- Python 3.10+ (probado con 3.14) · FastAPI · Pydantic
- pytest + TestClient (tests automáticos)

## Instalación
```bash
git clone https://github.com/diegolinesp/fbp-u3-api-data-structures.git
cd fbp-u3-api-data-structures
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecución
```bash
fastapi dev app/main.py
```
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

Los datos se guardan en `data/data.json`, que se crea con la primera escritura y no se versiona.

## Estructura
```
├── app/
│   ├── main.py              # Crea la app e incluye los routers
│   ├── schemas.py           # Modelos Pydantic (validación)
│   ├── storage.py           # Almacén: BST + lista enlazada + persistencia JSON
│   ├── routers/
│   │   ├── products.py      # Endpoints de productos
│   │   └── orders.py        # Endpoints de pedidos
│   └── structures/
│       ├── bst.py           # Árbol binario de búsqueda
│       └── linked_list.py   # Lista enlazada simple
├── data/                    # Persistencia JSON (no se versiona)
├── tests/
│   ├── unit/                # Tests de las estructuras y del almacén
│   └── integration/         # Tests de los endpoints
├── pytest.ini
└── requirements.txt
```

## Endpoints
| Método | Ruta | Descripción |
|---|---|---|
| POST | `/products` | Crea un producto |
| GET | `/products/{id}` | Obtiene un producto |
| DELETE | `/products/{id}` | Elimina un producto |
| POST | `/orders` | Crea un pedido |
| GET | `/orders` | Lista todos los pedidos |
| GET | `/orders/{id}` | Obtiene un pedido |
| PUT | `/orders/{id}` | Actualiza un pedido (sustitución completa) |
| DELETE | `/orders/{id}` | Elimina un pedido |

Ejemplos de cuerpo:
```json
POST /products
{"id": 50, "name": "Teclado mecánico", "description": "Switches rojos", "price": 59.99}

POST /orders
{"items": [{"product_id": 50, "quantity": 2}]}
```
Los importes (`price`, `unit_price`, `total`) son `Decimal` y se devuelven como texto
(`"59.99"`) para no perder precisión.

Cada línea de un pedido guarda una copia del nombre y el precio del producto, así que
eliminar un producto no altera los pedidos existentes; solo impide usarlo en pedidos nuevos.

## Códigos de respuesta
| Código | Significado |
|---|---|
| 200 / 201 / 204 | Éxito / recurso creado / eliminado sin contenido |
| 404 | Producto o pedido no encontrado (también si un pedido incluye productos inexistentes) |
| 409 | Ya existe un producto con ese ID |
| 422 | Error de validación de datos |

## Estructuras de datos
| Operación | Estructura | Coste |
|---|---|---|
| Crear / consultar / eliminar producto | BST: inserción / búsqueda / eliminación | O(log n) de media; O(n) si el árbol degenera |
| Crear pedido | Lista: inserción al final (puntero a la cola) | O(1), más la validación de sus productos en el BST |
| Consultar / actualizar / eliminar pedido | Lista: recorrido | O(n) |
| Listar pedidos | Lista: recorrido | O(n) |

El BST no se autoequilibra: si los productos se dan de alta con IDs crecientes, degenera
en una lista. Un árbol AVL lo evitaría.

## Pruebas
```bash
pytest -v                    # todos los tests
pytest tests/unit            # solo estructuras y almacén
pytest tests/integration     # solo endpoints
```