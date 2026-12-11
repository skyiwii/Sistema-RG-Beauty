from .services import clasificar_stock


def serialize_product(product):
    prices = getattr(product, "api_current_prices", None)
    if prices is None:
        prices = product.precios.filter(
            activo=True,
            fecha_fin__isnull=True,
        ).order_by("-fecha_inicio", "-pk")
    current_price = next(iter(prices), None)

    return {
        "id": product.pk,
        "sku": product.sku,
        "name": product.nombre,
        "description": product.descripcion,
        "category": {
            "id": product.categoria_id,
            "name": product.categoria.nombre,
        },
        "brand": {
            "id": product.marca_id,
            "name": product.marca.nombre,
        },
        "current_price": str(current_price.precio) if current_price else None,
    }


def serialize_stock(stock):
    return {
        "product": {
            "id": stock.producto_id,
            "sku": stock.producto.sku,
            "name": stock.producto.nombre,
            "category": {
                "id": stock.producto.categoria_id,
                "name": stock.producto.categoria.nombre,
            },
            "brand": {
                "id": stock.producto.marca_id,
                "name": stock.producto.marca.nombre,
            },
        },
        "inventory": {
            "id": stock.inventario_id,
            "name": stock.inventario.nombre,
        },
        "quantity": stock.cantidad_actual,
        "status": clasificar_stock(stock.cantidad_actual),
        "updated_at": stock.fecha_actualizacion.isoformat(),
    }


def serialize_stock_legacy(stock):
    return {
        "product": {
            "id": stock.producto_id,
            "sku": stock.producto.sku,
            "name": stock.producto.nombre,
            "category": stock.producto.categoria.nombre,
            "brand": stock.producto.marca.nombre,
        },
        "inventory": {
            "id": stock.inventario_id,
            "name": stock.inventario.nombre,
        },
        "quantity": stock.cantidad_actual,
        "status": clasificar_stock(stock.cantidad_actual),
    }
