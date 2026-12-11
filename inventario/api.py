import logging
import secrets
from functools import wraps

from django.conf import settings
from django.core.paginator import EmptyPage, Paginator
from django.db import DatabaseError
from django.db.models import Prefetch, Q
from django.http import JsonResponse

from .models import (
    Producto,
    ProductoPrecio,
    Stock,
)
from .serializers import (
    serialize_product,
    serialize_stock,
    serialize_stock_legacy,
)
from .services import (
    LOW_STOCK_THRESHOLD,
    consultar_stock_bajo,
)

logger = logging.getLogger(__name__)
MAX_PAGE_SIZE = 100


def api_read_required(permission):
    def decorator(view):
        @wraps(view)
        def wrapped(request, *args, **kwargs):
            if request.method != "GET":
                response = JsonResponse(
                    {"error": "Este endpoint solo acepta solicitudes GET."},
                    status=405,
                )
                response["Allow"] = "GET"
                response["Cache-Control"] = "no-store"
                return response

            authorization = request.headers.get("Authorization", "")
            scheme, separator, credential = authorization.partition(" ")
            api_token_valid = bool(
                settings.INVENTORY_API_TOKEN
                and separator
                and scheme.lower() == "bearer"
                and credential
                and secrets.compare_digest(
                    credential.encode("utf-8"),
                    settings.INVENTORY_API_TOKEN.encode("utf-8"),
                )
            )

            if not api_token_valid and not request.user.is_authenticated:
                response = JsonResponse(
                    {"error": "Debes autenticarte para consultar la API."},
                    status=401,
                )
            elif (
                not api_token_valid
                and not request.user.is_superuser
                and not request.user.has_perm(permission)
            ):
                response = JsonResponse(
                    {"error": "No tienes permiso para consultar estos datos."},
                    status=403,
                )
            else:
                response = view(request, *args, **kwargs)
            response["Cache-Control"] = "no-store"
            return response

        return wrapped

    return decorator


def _product_queryset():
    current_prices = ProductoPrecio.objects.filter(
        activo=True,
        fecha_fin__isnull=True,
    ).order_by("-fecha_inicio", "-pk")
    return Producto.objects.select_related(
        "categoria",
        "marca",
    ).prefetch_related(
        Prefetch(
            "precios",
            queryset=current_prices,
            to_attr="api_current_prices",
        )
    )


def _paginated_response(request, queryset, serializer, *, extra=None):
    try:
        page_number = int(request.GET.get("page", "1"))
        page_size = int(request.GET.get("page_size", "25"))
        if page_number < 1 or not 1 <= page_size <= MAX_PAGE_SIZE:
            raise ValueError
    except (TypeError, ValueError):
        return JsonResponse(
            {
                "error": (
                    "La paginación requiere page >= 1 y "
                    f"page_size entre 1 y {MAX_PAGE_SIZE}."
                )
            },
            status=400,
        )

    try:
        paginator = Paginator(queryset, page_size)
        page = paginator.page(page_number)
        results = [serializer(item) for item in page.object_list]
    except EmptyPage:
        return JsonResponse(
            {"error": "La página solicitada no existe."},
            status=404,
        )
    except DatabaseError:
        logger.exception("Error consultando datos de la API de inventario")
        return JsonResponse(
            {"error": "No se pudieron consultar los datos del inventario."},
            status=503,
        )

    payload = {
        "count": paginator.count,
        "page": page.number,
        "page_size": page_size,
        "total_pages": paginator.num_pages,
        "next_page": page.next_page_number() if page.has_next() else None,
        "previous_page": page.previous_page_number() if page.has_previous() else None,
        "results": results,
    }
    if extra:
        payload.update(extra)
    return JsonResponse(payload)


def _positive_filter(request, name):
    value = request.GET.get(name, "").strip()
    if not value:
        return None, None
    try:
        parsed = int(value)
        if parsed <= 0:
            raise ValueError
    except ValueError:
        return None, JsonResponse(
            {"error": f"El filtro «{name}» debe ser un identificador positivo."},
            status=400,
        )
    return parsed, None


@api_read_required("inventario.view_producto")
def api_productos(request):
    queryset = _product_queryset().filter(activo=True, archivado=False)
    search = request.GET.get("buscar", "").strip()
    if search:
        queryset = queryset.filter(Q(nombre__icontains=search) | Q(sku__icontains=search))

    category_id, error = _positive_filter(request, "categoria")
    if error:
        return error
    brand_id, error = _positive_filter(request, "marca")
    if error:
        return error
    if category_id is not None:
        queryset = queryset.filter(categoria_id=category_id)
    if brand_id is not None:
        queryset = queryset.filter(marca_id=brand_id)

    return _paginated_response(
        request,
        queryset.order_by("nombre", "pk"),
        serialize_product,
    )


@api_read_required("inventario.view_producto")
def api_producto_detalle(request, product_id):
    try:
        product = _product_queryset().filter(
            pk=product_id,
            activo=True,
            archivado=False,
        ).first()
        if product is None:
            return JsonResponse(
                {"error": "No se encontró un producto activo con ese identificador."},
                status=404,
            )
        stocks = list(
            Stock.objects.filter(
                producto=product,
                inventario__activo=True,
            )
            .select_related("producto__categoria", "producto__marca", "inventario")
            .order_by("inventario__nombre")
        )
        payload = serialize_product(product)
        payload["stocks"] = [serialize_stock(stock) for stock in stocks]
        payload["total_stock"] = sum(stock.cantidad_actual for stock in stocks)
    except DatabaseError:
        logger.exception("Error consultando el detalle de producto desde la API")
        return JsonResponse(
            {"error": "No se pudo consultar el producto."},
            status=503,
        )
    return JsonResponse(payload)


@api_read_required("inventario.view_stock")
def api_existencias(request):
    queryset = Stock.objects.filter(
        producto__activo=True,
        producto__archivado=False,
        inventario__activo=True,
    ).select_related(
        "producto__categoria",
        "producto__marca",
        "inventario",
    )

    inventory_id, error = _positive_filter(request, "inventario")
    if error:
        return error
    product_id, error = _positive_filter(request, "producto")
    if error:
        return error
    if inventory_id is not None:
        queryset = queryset.filter(inventario_id=inventory_id)
    if product_id is not None:
        queryset = queryset.filter(producto_id=product_id)

    status = request.GET.get("estado", "").strip().lower()
    if status == "bajo":
        queryset = queryset.filter(
            cantidad_actual__gt=0,
            cantidad_actual__lte=LOW_STOCK_THRESHOLD,
        )
    elif status == "agotado":
        queryset = queryset.filter(cantidad_actual=0)
    elif status == "disponible":
        queryset = queryset.filter(cantidad_actual__gt=LOW_STOCK_THRESHOLD)
    elif status:
        return JsonResponse(
            {"error": "El filtro estado acepta bajo, agotado o disponible."},
            status=400,
        )

    return _paginated_response(
        request,
        queryset.order_by(
            "producto__nombre",
            "inventario__nombre",
            "pk",
        ),
        serialize_stock,
    )


@api_read_required("inventario.view_stock")
def api_stock_bajo_v1(request):
    return _paginated_response(
        request,
        consultar_stock_bajo(),
        serialize_stock,
        extra={"threshold": LOW_STOCK_THRESHOLD},
    )


@api_read_required("inventario.view_stock")
def api_stock_bajo(request):
    try:
        results = [
            serialize_stock_legacy(stock)
            for stock in consultar_stock_bajo()
        ]
    except DatabaseError:
        logger.exception("Error consultando la API de stock bajo")
        return JsonResponse(
            {"error": "No se pudo consultar el inventario."},
            status=503,
        )
    return JsonResponse(
        {
            "threshold": LOW_STOCK_THRESHOLD,
            "count": len(results),
            "results": results,
        }
    )
