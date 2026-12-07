from fastapi import APIRouter, Depends, HTTPException, Path, Response

from app.schemas import Product
from app.storage import Store, get_store
from app.structures.bst import DuplicateKeyError

router = APIRouter(prefix="/products", tags=["Productos"])


@router.post("", response_model=Product, status_code=201, summary="Crea un producto")
async def create_product(product: Product, store: Store = Depends(get_store)):
    try:
        store.products.insert(product.id, product)  # O(log n) en un árbol equilibrado
    except DuplicateKeyError:
        # El BST no admite claves repetidas: un ID ya existente es un conflicto
        raise HTTPException(status_code=409,
                            detail=f"Ya existe un producto con ID {product.id}")
    store.save()
    return product


@router.get("/{product_id}", response_model=Product, summary="Obtiene un producto")
async def get_product(product_id: int = Path(..., ge=1),
                      store: Store = Depends(get_store)):
    product = store.products.search(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail=f"Producto {product_id} no encontrado")
    return product


@router.delete("/{product_id}", status_code=204, summary="Elimina un producto")
async def delete_product(product_id: int = Path(..., ge=1),
                         store: Store = Depends(get_store)):
    # Los pedidos guardan una copia del producto, así que borrarlo no los altera
    if not store.products.remove(product_id):
        raise HTTPException(status_code=404, detail=f"Producto {product_id} no encontrado")
    store.save()
    return Response(status_code=204)