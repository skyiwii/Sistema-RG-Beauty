from django.urls import path

from . import api

app_name = "inventario_api"

urlpatterns = [
    path("productos/", api.api_productos, name="productos"),
    path(
        "productos/<int:product_id>/",
        api.api_producto_detalle,
        name="producto_detalle",
    ),
    path("inventario/existencias/", api.api_existencias, name="existencias"),
    path(
        "inventario/stock-bajo/",
        api.api_stock_bajo_v1,
        name="stock_bajo",
    ),
]
