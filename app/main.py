from fastapi import FastAPI

from app.routers import orders, products

app = FastAPI(
    title="Orders API",
    description="API REST de gestión de pedidos de una tienda en línea. Los productos "
                "se almacenan en un árbol binario de búsqueda y los pedidos en una "
                "lista enlazada, con persistencia en JSON.",
    version="1.0.0",
)

app.include_router(products.router)
app.include_router(orders.router)