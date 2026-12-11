import logging
import calendar
import smtplib
from collections import defaultdict
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group, Permission
from django.contrib.sessions.models import Session
from django.core.files.storage import default_storage
from django.core.paginator import Paginator
from django.core.exceptions import PermissionDenied
from django.db import DatabaseError, IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.db.models import Count, Prefetch, Q, Sum
from django.db.models.functions import Coalesce
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from .forms import (
    AjusteStockForm,
    CategoriaProductoForm,
    CuentaEquipoForm,
    ExistenciasFiltroForm,
    HistorialFiltroForm,
    MarcaForm,
    MovimientoStockForm,
    PerfilForm,
    ProductoForm,
)
from .image_processing import ajustar_imagen_producto
from .models import (
    CategoriaProducto,
    DetalleMovimiento,
    Inventario,
    Marca,
    MovimientoInventario,
    Producto,
    ProductoImagen,
    ProductoPrecio,
    RegistroAcceso,
    Stock,
    TipoMovimiento,
)
from .services import (
    LOW_STOCK_THRESHOLD,
    MovimientoStockError,
    clasificar_stock,
    registrar_movimiento_stock,
)
from .notifications import enviar_alerta_stock_bajo
from .roles import ADMIN_GROUP_NAME
from .session_utils import (
    ACCESS_RECORD_SESSION_KEY,
    hash_session_key,
)

logger = logging.getLogger(__name__)


def _notificar_stock_bajo(request, resultado, producto, inventario):
    try:
        enviado = enviar_alerta_stock_bajo(
            producto=producto,
            inventario=inventario,
            stock_anterior=resultado.stock_anterior,
            stock_nuevo=resultado.stock_nuevo,
        )
    except (OSError, smtplib.SMTPException, ValueError):
        logger.exception("No se pudo enviar la alerta de stock bajo")
        messages.warning(
            request,
            "El movimiento se registró, pero no se pudo enviar la alerta por correo. "
            "Comprueba la configuración SMTP.",
        )
        return

    if enviado is True:
        messages.info(request, "Se envió una alerta de stock bajo al correo configurado.")
    elif enviado is False:
        messages.warning(
            request,
            "El movimiento se registró, pero el servidor de correo no confirmó el envío.",
        )


def _delete_product_image_file(file_name):
    if not file_name or not file_name.startswith("productos/"):
        return True
    try:
        default_storage.delete(file_name)
    except OSError:
        logger.exception("No se pudo borrar un archivo de imagen de producto")
        return False
    return True


@login_required
def dashboard(request):
    _verificar_permiso(request.user, "inventario.view_stock")
    dashboard_error = None
    stats = None
    alertas_stock = []
    movimientos_recientes = []
    grafico_movimientos = []
    grafico_maximo = 1
    productos_mayor_entrada = []
    productos_menor_entrada = []
    productos_mayor_salida = []
    productos_menor_salida = []

    # Filtros del dashboard. El gráfico admite año, mes, tipo y producto.
    fecha_actual = timezone.localdate()
    try:
        anio_filtro = int(request.GET.get("anio", fecha_actual.year))
    except (TypeError, ValueError):
        anio_filtro = fecha_actual.year
    try:
        mes_filtro = int(request.GET.get("mes", 0) or 0)
        if mes_filtro < 0 or mes_filtro > 12:
            mes_filtro = 0
    except (TypeError, ValueError):
        mes_filtro = 0
    tipo_filtro = request.GET.get("tipo", "todos")
    if tipo_filtro not in ("todos", "entrada", "salida"):
        tipo_filtro = "todos"
    try:
        producto_filtro = int(request.GET.get("producto", 0) or 0)
    except (TypeError, ValueError):
        producto_filtro = 0

    try:
        stocks_activos = Stock.objects.filter(
            producto__activo=True,
            inventario__activo=True,
        )
        stats = stocks_activos.aggregate(
            productos_activos=Count("producto_id", distinct=True),
            unidades_stock=Coalesce(Sum("cantidad_actual"), 0),
            productos_stock_bajo=Count(
                "producto_id",
                filter=Q(cantidad_actual__gt=0, cantidad_actual__lte=LOW_STOCK_THRESHOLD),
            ),
            productos_agotados=Count("producto_id", filter=Q(cantidad_actual=0)),
        )
        alertas_stock = list(
            stocks_activos.select_related("producto", "inventario")
            .filter(cantidad_actual__lte=LOW_STOCK_THRESHOLD)
            .order_by("cantidad_actual", "producto__nombre", "inventario__nombre")[:5]
        )

        productos_filtro = Producto.objects.filter(activo=True, archivado=False).order_by("nombre")
        # Excluir movimientos sin fecha antes de obtener los años.
        # Algunas bases de datos antiguas pueden contener NULL aunque el modelo
        # actual defina fecha como obligatoria.
        anios_disponibles = list(
            MovimientoInventario.objects.filter(fecha__isnull=False).dates(
                "fecha", "year", order="DESC"
            )
        )
        anios = sorted(
            {fecha.year for fecha in anios_disponibles if fecha is not None}
            | {fecha_actual.year},
            reverse=True,
        )

        if request.user.has_perm("inventario.view_movimientoinventario"):
            movimientos_recientes = list(
                DetalleMovimiento.objects.select_related(
                    "producto", "movimiento__tipo_movimiento"
                ).order_by("-movimiento__fecha", "-movimiento__id_movimiento", "-id_detalle_movimiento")[:5]
            )

            # Rango temporal: mes seleccionado o año completo.
            if mes_filtro:
                inicio_periodo = timezone.make_aware(
                    datetime(anio_filtro, mes_filtro, 1)
                )

                if mes_filtro == 12:
                    fin_periodo = timezone.make_aware(
                        datetime(anio_filtro + 1, 1, 1)
                    )
                else:
                    fin_periodo = timezone.make_aware(
                        datetime(anio_filtro, mes_filtro + 1, 1)
                    )

                meses = [(anio_filtro, mes_filtro)]

            else:
                meses = [(anio_filtro, mes) for mes in range(1, 13)]

                inicio_periodo = timezone.make_aware(
                    datetime(anio_filtro, 1, 1)
                )
                fin_periodo = timezone.make_aware(
                    datetime(anio_filtro + 1, 1, 1)
                )

            base_detalles = DetalleMovimiento.objects.select_related(
                "producto", "movimiento__tipo_movimiento"
            ).filter(
                movimiento__fecha__gte=inicio_periodo,
                movimiento__fecha__lt=fin_periodo,
                movimiento__tipo_movimiento__nombre__in=["Entrada", "Salida"],
            )
            detalles_grafico = base_detalles
            if tipo_filtro in ("entrada", "salida"):
                detalles_grafico = detalles_grafico.filter(
                    movimiento__tipo_movimiento__nombre__iexact=tipo_filtro
                )
            if producto_filtro:
                detalles_grafico = detalles_grafico.filter(producto_id=producto_filtro)

            acumulados = defaultdict(lambda: {"entradas": 0, "salidas": 0})
            for detalle in detalles_grafico.iterator():
                fecha = timezone.localtime(detalle.movimiento.fecha)
                tipo = detalle.movimiento.tipo_movimiento.nombre.strip().lower()
                if tipo in ("entrada", "salida"):
                    acumulados[(fecha.year, fecha.month)]["entradas" if tipo == "entrada" else "salidas"] += detalle.cantidad

            nombres_meses = ("Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre")
            for anio_mes in meses:
                valores = acumulados[anio_mes]
                grafico_movimientos.append({
                    "mes": f"{nombres_meses[anio_mes[1] - 1]} {anio_mes[0]}",
                    "entradas": valores["entradas"],
                    "salidas": valores["salidas"],
                })
            grafico_maximo = max([max(item["entradas"], item["salidas"]) for item in grafico_movimientos] or [1]) or 1

            # Rankings por unidades movidas. Las salidas se consideran ventas según la regla del negocio.
            detalles_ranking = base_detalles.values(
                "producto_id", "producto__nombre", "movimiento__tipo_movimiento__nombre"
            ).annotate(total=Sum("cantidad"))
            totales = {"entrada": {}, "salida": {}}
            nombres = {}
            for fila in detalles_ranking:
                tipo = fila["movimiento__tipo_movimiento__nombre"].strip().lower()
                if tipo in totales:
                    totales[tipo][fila["producto_id"]] = fila["total"] or 0
                    nombres[fila["producto_id"]] = fila["producto__nombre"]
            productos_activos = list(productos_filtro.values("id_producto", "nombre"))
            for producto in productos_activos:
                nombres[producto["id_producto"]] = producto["nombre"]
            def crear_ranking(tipo, descendente):
                pares = [(pid, totales[tipo].get(pid, 0), nombre) for pid, nombre in nombres.items()]
                pares.sort(key=lambda elemento: ((-elemento[1] if descendente else elemento[1]), elemento[2].lower()))
                return [{"nombre": nombre, "cantidad": cantidad} for _, cantidad, nombre in pares[:5]]
            productos_mayor_entrada = crear_ranking("entrada", True)
            productos_menor_entrada = crear_ranking("entrada", False)
            productos_mayor_salida = crear_ranking("salida", True)
            productos_menor_salida = crear_ranking("salida", False)

    except (DatabaseError, ValueError):
        logger.exception("Error cargando los indicadores del dashboard")
        dashboard_error = "No se pudieron cargar los datos del inventario. Comprueba la conexión y las tablas de MySQL."

    context = {
        "dashboard_error": dashboard_error,
        "productos_activos": stats["productos_activos"] if stats else None,
        "unidades_stock": stats["unidades_stock"] if stats else None,
        "productos_stock_bajo": stats["productos_stock_bajo"] if stats else None,
        "productos_agotados": stats["productos_agotados"] if stats else None,
        "low_stock_threshold": LOW_STOCK_THRESHOLD,
        "alertas_stock": alertas_stock,
        "movimientos_recientes": movimientos_recientes,
        "grafico_movimientos": grafico_movimientos,
        "grafico_maximo": grafico_maximo,
        "productos_filtro": productos_filtro,
        "anios_disponibles": anios if 'anios' in locals() else [fecha_actual.year],
        "anio_seleccionado": anio_filtro,
        "mes_seleccionado": mes_filtro,
        "tipo_seleccionado": tipo_filtro,
        "producto_seleccionado": producto_filtro,
        "productos_mayor_entrada": productos_mayor_entrada,
        "productos_menor_entrada": productos_menor_entrada,
        "productos_mayor_salida": productos_mayor_salida,
        "productos_menor_salida": productos_menor_salida,
    }
    return render(request, "dashboard/index.html", context)


@login_required
def cuenta(request):
    if request.method == "POST":
        form = PerfilForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Los datos de tu cuenta se actualizaron correctamente.")
            return redirect("inventario:cuenta")
    else:
        form = PerfilForm(instance=request.user)

    return render(request, "inventario/cuenta.html", {
        "form": form,
        "rol_cuenta": (
            "Cuenta técnica"
            if request.user.is_superuser
            else "Administradora"
            if _es_administradora(request.user)
            else "Asistenta"
        ),
        "puede_administrar_cuentas": _es_administradora(request.user),
        "puede_ver_historial_accesos": (
            request.user.is_superuser
            or request.user.has_perm("inventario.view_access_history")
        ),
        "puede_activar_cuenta_administradora": request.user.is_superuser,
        "cuentas_activas": (
            get_user_model().objects.filter(is_active=True, is_superuser=False).count()
            if _es_administradora(request.user)
            else None
        ),
    })


@login_required
def cambiar_contrasena(request):
    if request.method == "POST":
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            usuario = form.save()
            update_session_auth_hash(request, usuario)
            session_key = request.session.session_key
            if session_key:
                RegistroAcceso.objects.filter(
                    pk=request.session.get(ACCESS_RECORD_SESSION_KEY),
                    usuario=usuario,
                    cierre__isnull=True,
                ).update(clave_sesion_hash=hash_session_key(session_key))
            messages.success(request, "Tu contraseña se actualizó correctamente.")
            return redirect("inventario:cuenta")
    else:
        form = PasswordChangeForm(request.user)

    return render(request, "inventario/cambiar_contrasena.html", {"form": form})


def _verificar_duena(usuario):
    _verificar_permiso(usuario, "inventario.manage_team_accounts")


def _es_administradora(usuario):
    return (
        usuario.is_superuser
        or usuario.has_perm("inventario.manage_team_accounts")
    )


def _es_cuenta_administradora(usuario):
    return usuario.groups.filter(name=ADMIN_GROUP_NAME).exists()


def _hay_otra_administradora_activa(excluir_usuario_id):
    return get_user_model().objects.filter(
        is_active=True,
        is_superuser=False,
        groups__name=ADMIN_GROUP_NAME,
    ).exclude(pk=excluir_usuario_id).exists()


def _verificar_permiso(usuario, permission):
    if not usuario.is_superuser and not usuario.has_perm(permission):
        raise PermissionDenied


@login_required
@require_POST
def activar_cuenta_administradora(request):
    if not request.user.is_superuser:
        raise PermissionDenied
    try:
        grupo = Group.objects.get(name=ADMIN_GROUP_NAME)
    except Group.DoesNotExist as exc:
        messages.error(
            request,
            "Los roles no están configurados. Pide al administrador técnico que "
            "ejecute setup_inventory.",
        )
        return redirect("inventario:cuenta")
    if not grupo.permissions.filter(
        content_type__app_label="inventario",
        codename="manage_team_accounts",
    ).exists():
        messages.error(
            request,
            "El rol Administradora no tiene sus permisos configurados. "
            "Ejecuta setup_inventory antes de continuar.",
        )
        return redirect("inventario:cuenta")
    if grupo.permissions.count() < Permission.objects.filter(
        content_type__app_label="inventario",
    ).count():
        messages.error(
            request,
            "El rol Administradora está incompleto. Ejecuta setup_inventory "
            "antes de continuar.",
        )
        return redirect("inventario:cuenta")
    request.user.groups.add(grupo)
    request.user.is_superuser = False
    request.user.is_staff = False
    request.user.save(update_fields=["is_superuser", "is_staff"])
    messages.success(
        request,
        "Tu cuenta ahora es Administradora de la aplicación. "
        "Ya no necesita acceso a Django Admin.",
    )
    return redirect("inventario:cuenta")


@login_required
def cuentas_equipo(request):
    _verificar_duena(request.user)
    User = get_user_model()
    cuentas = User.objects.filter(is_superuser=False).prefetch_related("groups").order_by("username")
    return render(request, "inventario/cuentas_equipo.html", {"cuentas": cuentas})


@login_required
def historial_accesos(request):
    _verificar_permiso(request.user, "inventario.view_access_history")
    eventos = Paginator(
        RegistroAcceso.objects.select_related("usuario"),
        50,
    ).get_page(request.GET.get("page"))
    sesiones_vigentes = {
        hash_session_key(session_key)
        for session_key in Session.objects.filter(
            expire_date__gt=timezone.now(),
        ).values_list("session_key", flat=True)
    }
    for evento in eventos:
        evento.sesion_activa = (
            evento.cierre is None
            and evento.clave_sesion_hash in sesiones_vigentes
            and evento.usuario is not None
            and evento.usuario.is_active
        )
    return render(request, "inventario/historial_accesos.html", {
        "eventos": eventos,
        "sesiones_activas": sum(evento.sesion_activa for evento in eventos),
    })


@login_required
def cuenta_equipo_nueva(request):
    _verificar_duena(request.user)
    if request.method == "POST":
        form = CuentaEquipoForm(request.POST)
        if form.is_valid():
            cuenta = form.save()
            messages.success(request, f"La cuenta «{cuenta.username}» fue creada.")
            return redirect("inventario:cuentas_equipo")
    else:
        form = CuentaEquipoForm()

    return render(request, "inventario/cuenta_equipo_form.html", {
        "form": form,
        "titulo": "Crear cuenta del equipo",
    })


@login_required
def cuenta_equipo_editar(request, user_id):
    _verificar_duena(request.user)
    User = get_user_model()
    cuenta = get_object_or_404(User, pk=user_id, is_superuser=False)
    if request.method == "POST":
        form = CuentaEquipoForm(request.POST, instance=cuenta)
        if form.is_valid():
            loses_last_admin = (
                cuenta.is_active
                and _es_cuenta_administradora(cuenta)
                and form.cleaned_data["role"] != ADMIN_GROUP_NAME
                and not _hay_otra_administradora_activa(cuenta.pk)
            )
            if loses_last_admin:
                form.add_error(
                    "role",
                    "No puedes quitar el rol a la última Administradora activa. "
                    "Crea otra cuenta Administradora primero.",
                )
            else:
                form.save()
                messages.success(request, f"La cuenta «{cuenta.username}» fue actualizada.")
                return redirect("inventario:cuentas_equipo")
    else:
        form = CuentaEquipoForm(instance=cuenta)

    return render(request, "inventario/cuenta_equipo_form.html", {
        "form": form,
        "cuenta": cuenta,
        "titulo": "Editar cuenta del equipo",
    })


@login_required
@require_POST
def cuenta_equipo_cambiar_estado(request, user_id):
    _verificar_duena(request.user)
    User = get_user_model()
    cuenta = get_object_or_404(User, pk=user_id, is_superuser=False)
    if cuenta.pk == request.user.pk and cuenta.is_active:
        messages.error(request, "No puedes desactivar tu propia cuenta.")
        return redirect("inventario:cuentas_equipo")
    if (
        cuenta.is_active
        and _es_cuenta_administradora(cuenta)
        and not _hay_otra_administradora_activa(cuenta.pk)
    ):
        messages.error(
            request,
            "No puedes desactivar a la última Administradora activa. "
            "Crea otra cuenta Administradora primero.",
        )
        return redirect("inventario:cuentas_equipo")
    cuenta.is_active = not cuenta.is_active
    cuenta.save(update_fields=["is_active"])
    estado = "activada" if cuenta.is_active else "desactivada"
    messages.success(request, f"La cuenta «{cuenta.username}» fue {estado}.")
    return redirect("inventario:cuentas_equipo")


def _productos_lista(request):
    buscar = request.GET.get("buscar", "").strip()
    categoria_id = request.GET.get("categoria", "").strip()
    marca_id = request.GET.get("marca", "").strip()
    estado = request.GET.get("estado", "").strip()

    productos = Producto.objects.select_related(
        "categoria",
        "marca",
        "creado_por",
    ).prefetch_related(
        Prefetch("precios", queryset=ProductoPrecio.objects.order_by("-fecha_inicio"))
    )
    if buscar:
        productos = productos.filter(
            Q(nombre__icontains=buscar)
            | Q(sku__icontains=buscar)
            | Q(marca__nombre__icontains=buscar)
            | Q(categoria__nombre__icontains=buscar)
        )
    if categoria_id:
        if categoria_id.isdigit():
            productos = productos.filter(categoria_id=int(categoria_id))
        else:
            productos = productos.none()
    if marca_id:
        if marca_id.isdigit():
            productos = productos.filter(marca_id=int(marca_id))
        else:
            productos = productos.none()
    if estado == "activo":
        productos = productos.filter(activo=True, archivado=False)
    elif estado == "inactivo":
        productos = productos.filter(activo=False, archivado=False)
    elif estado == "archivado":
        productos = productos.filter(archivado=True)
    else:
        productos = productos.filter(archivado=False)

    categorias = CategoriaProducto.objects.filter(activo=True).order_by("nombre")
    marcas = Marca.objects.all().order_by("nombre")
    page_obj = Paginator(productos.order_by("nombre"), 10).get_page(
        request.GET.get("page", 1)
    )
    filter_params = request.GET.copy()
    filter_params.pop("page", None)
    return render(request, "inventario/productos_lista.html", {
        "page_obj": page_obj,
        "categorias": categorias,
        "marcas": marcas,
        "buscar": buscar,
        "categoria_seleccionada": categoria_id,
        "marca_seleccionada": marca_id,
        "estado_seleccionado": estado,
        "filter_query": filter_params.urlencode(),
    })


@login_required
def productos_lista(request):
    _verificar_permiso(request.user, "inventario.view_producto")
    return _productos_lista(request)


@login_required
def mis_productos(request):
    return redirect("inventario:productos_lista")


@login_required
def producto_detalle(request, id_producto):
    _verificar_permiso(request.user, "inventario.view_producto")
    producto = get_object_or_404(
        Producto.objects.select_related(
            "categoria",
            "marca",
            "creado_por",
        ).prefetch_related(
            Prefetch(
                "precios",
                queryset=ProductoPrecio.objects.order_by("-fecha_inicio"),
            ),
            Prefetch(
                "imagenes",
                queryset=ProductoImagen.objects.filter(
                    activo=True,
                    principal=True,
                ).order_by("orden"),
            ),
        ),
        pk=id_producto,
    )
    precios = list(producto.precios.all())
    imagen_producto = next(iter(producto.imagenes.all()), None)
    puede_ver_existencias = (
        request.user.is_superuser
        or request.user.has_perm("inventario.view_stock")
    )
    precio_actual = next(
        (
            precio
            for precio in precios
            if precio.activo and precio.fecha_fin is None
        ),
        None,
    )
    existencias = (
        list(
            Stock.objects.filter(
                producto=producto,
                inventario__activo=True,
            ).select_related("inventario").order_by("inventario__nombre")
        )
        if puede_ver_existencias
        else []
    )
    return render(request, "inventario/producto_detalle.html", {
        "producto": producto,
        "imagen_producto": imagen_producto,
        "precio_actual": precio_actual,
        "precios": precios,
        "existencias": existencias,
        "stock_total": sum(existencia.cantidad_actual for existencia in existencias),
        "puede_ver_existencias": puede_ver_existencias,
        "low_stock_threshold": LOW_STOCK_THRESHOLD,
        "puede_editar": _puede_editar_producto(request.user),
        "puede_registrar_movimiento": (
            request.user.is_superuser
            or request.user.has_perm("inventario.register_stock_movement")
        ),
    })


def _puede_editar_producto(usuario):
    return (
        usuario.is_superuser
        or usuario.has_perm("inventario.change_producto")
    )


def _verificar_permiso_producto(usuario):
    if not _puede_editar_producto(usuario):
        raise PermissionDenied


@login_required
def producto_form(request, id_producto=None):
    producto = get_object_or_404(Producto, pk=id_producto) if id_producto is not None else None
    imagen_producto = (
        ProductoImagen.objects.filter(
            producto=producto,
            orden=1,
            principal=True,
            activo=True,
        ).first()
        if producto
        else None
    )
    if producto is not None:
        _verificar_permiso_producto(request.user)
        if producto.archivado:
            raise PermissionDenied
    else:
        _verificar_permiso(request.user, "inventario.add_producto")

    if request.method == "POST":
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            nuevo_archivo = None
            archivo_anterior = None
            try:
                with transaction.atomic():
                    producto_guardado = form.save(commit=False)
                    if producto is None:
                        producto_guardado.activo = True
                        producto_guardado.creado_por = request.user
                    producto_guardado.save()

                    imagen_anterior = ProductoImagen.objects.filter(
                        producto=producto_guardado,
                        orden=1,
                    ).first()
                    imagen_subida = form.cleaned_data.get("imagen")
                    quitar_imagen = form.cleaned_data.get("eliminar_imagen")

                    if imagen_subida:
                        extension = {
                            "JPEG": ".jpg",
                            "PNG": ".png",
                            "WEBP": ".webp",
                        }[imagen_subida.image.format]
                        imagen_ajustada = ajustar_imagen_producto(
                            imagen_subida,
                            zoom=form.cleaned_data["image_zoom"],
                            posicion_x=form.cleaned_data["image_position_x"],
                            posicion_y=form.cleaned_data["image_position_y"],
                        )
                        nuevo_archivo = default_storage.save(
                            f"productos/{uuid4().hex}{extension}",
                            imagen_ajustada,
                        )
                        if imagen_anterior:
                            archivo_anterior = imagen_anterior.url
                            imagen_anterior.url = nuevo_archivo
                            imagen_anterior.texto_alternativo = producto_guardado.nombre
                            imagen_anterior.principal = True
                            imagen_anterior.activo = True
                            imagen_anterior.save(update_fields=[
                                "url",
                                "texto_alternativo",
                                "principal",
                                "activo",
                            ])
                        else:
                            ProductoImagen.objects.create(
                                producto=producto_guardado,
                                url=nuevo_archivo,
                                texto_alternativo=producto_guardado.nombre,
                                orden=1,
                                principal=True,
                                activo=True,
                            )
                    elif quitar_imagen and imagen_anterior:
                        archivo_anterior = imagen_anterior.url
                        imagen_anterior.delete()
                    elif imagen_anterior and form.cleaned_data["image_adjusted"]:
                        extension = Path(imagen_anterior.url).suffix.lower()
                        if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
                            raise ValueError("El formato de imagen guardado no es compatible.")
                        with default_storage.open(imagen_anterior.url, "rb") as imagen_actual:
                            imagen_ajustada = ajustar_imagen_producto(
                                imagen_actual,
                                zoom=form.cleaned_data["image_zoom"],
                                posicion_x=form.cleaned_data["image_position_x"],
                                posicion_y=form.cleaned_data["image_position_y"],
                            )
                        archivo_anterior = imagen_anterior.url
                        nuevo_archivo = default_storage.save(
                            f"productos/{uuid4().hex}{extension}",
                            imagen_ajustada,
                        )
                        imagen_anterior.url = nuevo_archivo
                        imagen_anterior.save(update_fields=["url"])

                    nuevo_precio = form.cleaned_data["precio"]
                    precio_actual = ProductoPrecio.objects.filter(
                        producto=producto_guardado,
                        activo=True,
                        fecha_fin__isnull=True,
                    ).order_by("-fecha_inicio").first()

                    if precio_actual is None or precio_actual.precio != nuevo_precio:
                        if precio_actual:
                            ahora = timezone.now()
                            # Asegura que fecha_fin sea posterior a fecha_inicio incluso con precisión de segundos.
                            if precio_actual.fecha_inicio and ahora <= precio_actual.fecha_inicio:
                                ahora = precio_actual.fecha_inicio + timedelta(seconds=1)
                            precio_actual.fecha_fin = ahora
                            precio_actual.activo = False
                            precio_actual.save(update_fields=["fecha_fin", "activo"])
                        ProductoPrecio.objects.create(
                            producto=producto_guardado,
                            precio=nuevo_precio,
                            activo=True,
                        )
                if archivo_anterior and archivo_anterior != nuevo_archivo:
                    if not _delete_product_image_file(archivo_anterior):
                        messages.warning(
                            request,
                            "El producto se guardó, pero no se pudo borrar el archivo de imagen anterior.",
                        )
                messages.success(request, "Producto guardado correctamente.")
                return redirect("inventario:productos_lista")
            except (OSError, ValueError):
                if nuevo_archivo:
                    _delete_product_image_file(nuevo_archivo)
                logger.exception("Error ajustando la imagen del producto")
                form.add_error(
                    "imagen",
                    "No se pudo ajustar o guardar la imagen. Intenta con otra imagen.",
                )
            except IntegrityError:
                if nuevo_archivo:
                    _delete_product_image_file(nuevo_archivo)
                form.add_error("sku", "El SKU ya existe o hay una restricción de la base de datos que impide guardar el producto.")
            except Exception:
                if nuevo_archivo:
                    _delete_product_image_file(nuevo_archivo)
                logger.exception("Error guardando producto")
                messages.error(request, "No se pudo guardar el producto. Comprueba la conexión y las tablas de MySQL.")
    else:
        form = ProductoForm(instance=producto)

    return render(request, "inventario/producto_form.html", {
        "form": form,
        "producto": producto,
        "imagen_producto": imagen_producto,
        "titulo": "Editar producto" if producto else "Registrar producto",
    })


@login_required
@require_POST
def producto_cambiar_estado(request, id_producto):
    _verificar_permiso_producto(request.user)
    producto = get_object_or_404(Producto, pk=id_producto, archivado=False)
    producto.activo = not producto.activo
    producto.save(update_fields=["activo"])
    if producto.activo:
        messages.success(request, f"El producto {producto.nombre} fue activado.")
    else:
        messages.success(
            request,
            f"El producto {producto.nombre} fue desactivado. Se conservaron sus registros.",
        )
    return redirect("inventario:productos_lista")


@login_required
@require_POST
def producto_eliminar(request, id_producto):
    _verificar_permiso(request.user, "inventario.delete_producto")
    with transaction.atomic():
        producto = get_object_or_404(
            Producto.objects.select_for_update(),
            pk=id_producto,
            archivado=False,
        )
        if producto.activo:
            messages.error(
                request,
                "Desactiva el producto antes de eliminarlo del catálogo.",
            )
            return redirect("inventario:productos_lista")
        nombre = producto.nombre
        producto.archivado = True
        producto.save(update_fields=["archivado"])
    messages.success(
        request,
        f"El producto {nombre} fue retirado definitivamente del catálogo. "
        "Se conservaron sus existencias y todo su historial.",
    )
    return redirect("inventario:productos_lista")


@login_required
def categorias_lista(request):
    _verificar_permiso(request.user, "inventario.view_categoriaproducto")
    buscar = request.GET.get("buscar", "").strip()
    estado = request.GET.get("estado", "").strip()
    categorias = CategoriaProducto.objects.all()

    if buscar:
        categorias = categorias.filter(
            Q(nombre__icontains=buscar) | Q(descripcion__icontains=buscar)
        )
    if estado == "activo":
        categorias = categorias.filter(activo=True)
    elif estado == "inactivo":
        categorias = categorias.filter(activo=False)

    filter_params = request.GET.copy()
    filter_params.pop("page", None)

    categorias = Paginator(
        categorias.order_by("nombre"),
        15,
    ).get_page(request.GET.get("page", 1))

    return render(request, "inventario/categorias_lista.html", {
        "categorias": categorias,
        "buscar": buscar,
        "estado_seleccionado": estado,
        "filter_query": filter_params.urlencode(),
    })

@login_required
def categoria_form(request, id_categoria=None):
    categoria = (
        get_object_or_404(CategoriaProducto, pk=id_categoria)
        if id_categoria is not None
        else None
    )
    _verificar_permiso(
        request.user,
        "inventario.add_categoriaproducto"
        if categoria is None
        else "inventario.change_categoriaproducto",
    )

    if request.method == "POST":
        form = CategoriaProductoForm(request.POST, instance=categoria)
        if form.is_valid():
            try:
                with transaction.atomic():
                    form.save()
                messages.success(request, "Categoría guardada correctamente.")
                return redirect("inventario:categorias_lista")
            except IntegrityError:
                form.add_error("nombre", "Ya existe una categoría con ese nombre.")
    else:
        form = CategoriaProductoForm(instance=categoria)

    return render(request, "inventario/categoria_form.html", {
        "form": form,
        "categoria": categoria,
        "titulo": "Editar categoría" if categoria else "Registrar categoría",
    })


@login_required
@require_POST
def categoria_cambiar_estado(request, id_categoria):
    _verificar_permiso(request.user, "inventario.change_categoriaproducto")
    categoria = get_object_or_404(CategoriaProducto, pk=id_categoria)
    categoria.activo = not categoria.activo
    categoria.save(update_fields=["activo"])

    if categoria.activo:
        messages.success(request, f"La categoría {categoria.nombre} fue activada.")
    else:
        messages.success(
            request,
            f"La categoría {categoria.nombre} fue desactivada. Sus productos y registros se conservaron.",
        )
    return redirect("inventario:categorias_lista")


@login_required
@require_POST
def categoria_eliminar(request, id_categoria):
    _verificar_permiso(request.user, "inventario.delete_categoriaproducto")
    categoria = get_object_or_404(CategoriaProducto, pk=id_categoria)
    nombre = categoria.nombre
    try:
        categoria.delete()
    except ProtectedError:
        messages.error(
            request,
            f"No se puede eliminar la categoría {nombre} porque tiene productos asociados. "
            "Desactívala para conservar el historial.",
        )
    else:
        messages.success(request, f"La categoría {nombre} fue eliminada.")
    return redirect("inventario:categorias_lista")


@login_required
def marcas_lista(request):
    _verificar_permiso(request.user, "inventario.view_marca")
    buscar = request.GET.get("buscar", "").strip()
    estado = request.GET.get("estado", "").strip()
    marcas = Marca.objects.all()

    if buscar:
        marcas = marcas.filter(Q(nombre__icontains=buscar) | Q(descripcion__icontains=buscar))
    if estado == "activo":
        marcas = marcas.filter(activo=True)
    elif estado == "inactivo":
        marcas = marcas.filter(activo=False)

    filter_params = request.GET.copy()
    filter_params.pop("page", None)

    marcas = Paginator(
        marcas.order_by("nombre"),
        15,
    ).get_page(request.GET.get("page", 1))

    return render(request, "inventario/marcas_lista.html", {
        "marcas": marcas,
        "buscar": buscar,
        "estado_seleccionado": estado,
        "filter_query": filter_params.urlencode(),
    })


@login_required
def marca_form(request, id_marca=None):
    marca = get_object_or_404(Marca, pk=id_marca) if id_marca is not None else None
    _verificar_permiso(
        request.user,
        "inventario.add_marca" if marca is None else "inventario.change_marca",
    )

    if request.method == "POST":
        form = MarcaForm(request.POST, instance=marca)
        if form.is_valid():
            try:
                with transaction.atomic():
                    form.save()
                messages.success(request, "Marca guardada correctamente.")
                return redirect("inventario:marcas_lista")
            except IntegrityError:
                form.add_error("nombre", "Ya existe una marca con ese nombre.")
    else:
        form = MarcaForm(instance=marca)

    return render(request, "inventario/marca_form.html", {
        "form": form,
        "marca": marca,
        "titulo": "Editar marca" if marca else "Registrar marca",
    })


@login_required
@require_POST
def marca_cambiar_estado(request, id_marca):
    _verificar_permiso(request.user, "inventario.change_marca")
    marca = get_object_or_404(Marca, pk=id_marca)
    marca.activo = not marca.activo
    marca.save(update_fields=["activo"])

    if marca.activo:
        messages.success(request, f"La marca {marca.nombre} fue activada.")
    else:
        messages.success(
            request,
            f"La marca {marca.nombre} fue desactivada. Sus productos y registros se conservaron.",
        )
    return redirect("inventario:marcas_lista")


@login_required
@require_POST
def marca_eliminar(request, id_marca):
    _verificar_permiso(request.user, "inventario.delete_marca")
    marca = get_object_or_404(Marca, pk=id_marca)
    nombre = marca.nombre
    try:
        marca.delete()
    except ProtectedError:
        messages.error(
            request,
            f"No se puede eliminar la marca {nombre} porque tiene productos asociados. "
            "Desactívala para conservar el historial.",
        )
    else:
        messages.success(request, f"La marca {nombre} fue eliminada.")
    return redirect("inventario:marcas_lista")


@login_required
def stock_lista(request):
    _verificar_permiso(request.user, "inventario.view_stock")
    form = ExistenciasFiltroForm(request.GET)
    stock_rows = []
    stock_stats = None
    error = None
    current_page = 1
    total_pages = 1

    try:
        if form.is_valid():
            stocks = Stock.objects.filter(
                producto__activo=True,
                inventario__activo=True,
            ).select_related("producto__categoria", "inventario")
            buscar = form.cleaned_data["buscar"]
            inventario = form.cleaned_data["inventario"]
            estado = form.cleaned_data["estado"]

            if buscar:
                stocks = stocks.filter(
                    Q(producto__nombre__icontains=buscar)
                    | Q(producto__sku__icontains=buscar)
                )
            if inventario:
                stocks = stocks.filter(inventario=inventario)
            if estado == "agotado":
                stocks = stocks.filter(cantidad_actual=0)
            elif estado == "bajo":
                stocks = stocks.filter(
                    cantidad_actual__gt=0,
                    cantidad_actual__lte=LOW_STOCK_THRESHOLD,
                )
            elif estado == "disponible":
                stocks = stocks.filter(cantidad_actual__gt=LOW_STOCK_THRESHOLD)

            stock_stats = stocks.aggregate(
                productos=Count("producto_id", distinct=True),
                unidades=Coalesce(Sum("cantidad_actual"), 0),
                stock_bajo=Count(
                    "producto_id",
                    filter=Q(
                        cantidad_actual__gt=0,
                        cantidad_actual__lte=LOW_STOCK_THRESHOLD,
                    ),
                ),
                agotados=Count(
                    "producto_id",
                    filter=Q(cantidad_actual=0),
                ),
                total_filas=Count("producto_id"),
            )
            page_obj = Paginator(
                stocks.order_by("inventario__nombre", "producto__nombre"),
                25,
            ).get_page(request.GET.get("page", "1"))
            current_page = page_obj.number
            total_pages = page_obj.paginator.num_pages
            stock_rows = list(page_obj.object_list)
            for row in stock_rows:
                row.estado_stock = clasificar_stock(row.cantidad_actual)
    except DatabaseError:
        logger.exception("Error consultando las existencias")
        error = (
            "No se pudieron consultar las existencias. "
            "Comprueba la conexión y las tablas de MySQL."
        )

    filter_params = request.GET.copy()
    filter_params.pop("page", None)
    return render(request, "inventario/stock_lista.html", {
        "form": form,
        "stock_rows": stock_rows,
        "stock_stats": stock_stats,
        "error": error,
        "low_stock_threshold": LOW_STOCK_THRESHOLD,
        "current_page": current_page,
        "total_pages": total_pages,
        "filter_query": filter_params.urlencode(),
    })


@login_required
@require_GET
def stock_actual(request):
    _verificar_permiso(request.user, "inventario.view_stock")
    try:
        inventario_id = int(request.GET.get("inventario", ""))
        producto_id = int(request.GET.get("producto", ""))
        if inventario_id <= 0 or producto_id <= 0:
            raise ValueError
    except ValueError:
        return JsonResponse(
            {"error": "Selecciona un inventario y un producto válidos."},
            status=400,
        )

    try:
        Inventario.objects.only("pk").get(pk=inventario_id, activo=True)
        Producto.objects.only("pk").get(pk=producto_id, activo=True)
        cantidad_actual = Stock.objects.filter(
            inventario_id=inventario_id,
            producto_id=producto_id,
        ).values_list("cantidad_actual", flat=True).first()
    except (Inventario.DoesNotExist, Producto.DoesNotExist):
        return JsonResponse(
            {"error": "El inventario o el producto seleccionado ya no está activo."},
            status=404,
        )
    except DatabaseError:
        logger.exception("Error consultando stock actual")
        return JsonResponse(
            {"error": "No se pudo consultar el stock. Comprueba la conexión y las tablas de MySQL."},
            status=503,
        )

    return JsonResponse({"stock": cantidad_actual if cantidad_actual is not None else 0})


@require_GET
def api_stock_bajo(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {"error": "Debes iniciar sesión para consultar el inventario."},
            status=401,
        )
    if (
        not request.user.is_superuser
        and not request.user.has_perm("inventario.view_stock")
    ):
        return JsonResponse(
            {"error": "No tienes permiso para consultar el inventario."},
            status=403,
        )

    try:
        stocks = (
            Stock.objects.filter(
                producto__activo=True,
                inventario__activo=True,
                cantidad_actual__lte=LOW_STOCK_THRESHOLD,
            )
            .select_related("producto__categoria", "producto__marca", "inventario")
            .order_by(
                "cantidad_actual",
                "producto__nombre",
                "inventario__nombre",
            )
        )
        results = [
            {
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
            for stock in stocks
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


@login_required
def movimiento_form(request):
    _verificar_permiso(request.user, "inventario.register_stock_movement")
    configuracion_lista = False
    if request.method == "POST":
        form = MovimientoStockForm(request.POST)
        configuracion_lista = (
            form.fields["inventario"].queryset.exists()
            and form.fields["producto"].queryset.exists()
            and form.fields["tipo_movimiento"].queryset.count() == 2
        )
        if form.is_valid():
            try:
                resultado = registrar_movimiento_stock(
                    inventario_id=form.cleaned_data["inventario"].pk,
                    producto_id=form.cleaned_data["producto"].pk,
                    tipo=form.cleaned_data["tipo_movimiento"].nombre,
                    cantidad=form.cleaned_data["cantidad"],
                    motivo=form.cleaned_data["motivo"],
                    observacion=form.cleaned_data["observacion"],
                    fecha=form.cleaned_data["fecha"],
                    usuario=request.user,
                )
            except MovimientoStockError as exc:
                form.add_error(None, str(exc))
            except DatabaseError:
                logger.exception("Error registrando movimiento de stock")
                form.add_error(
                    None,
                    "No se pudo registrar el movimiento. Comprueba la conexión y las tablas de MySQL.",
                )
            else:
                _notificar_stock_bajo(
                    request,
                    resultado,
                    form.cleaned_data["producto"],
                    form.cleaned_data["inventario"],
                )
                messages.success(
                    request,
                    f"Movimiento registrado. Stock actualizado de "
                    f"{resultado.stock_anterior} a {resultado.stock_nuevo} unidades.",
                )
                return redirect("inventario:movimiento_form")
    else:
        initial = {
            "fecha": timezone.localtime().strftime("%Y-%m-%dT%H:%M"),
        }
        producto_id = request.GET.get("producto", "").strip()
        if producto_id.isdigit():
            initial["producto"] = producto_id
        form = MovimientoStockForm(initial=initial)
        configuracion_lista = (
            form.fields["inventario"].queryset.exists()
            and form.fields["producto"].queryset.exists()
            and form.fields["tipo_movimiento"].queryset.count() == 2
        )

    return render(request, "inventario/movimiento_form.html", {
        "form": form,
        "configuracion_lista": configuracion_lista,
    })


@login_required
def ajustes_stock(request):
    _verificar_permiso(request.user, "inventario.adjust_stock")
    configuracion_lista = False
    if request.method == "POST":
        form = AjusteStockForm(request.POST)
        configuracion_lista = (
            form.fields["inventario"].queryset.exists()
            and form.fields["producto"].queryset.exists()
            and TipoMovimiento.objects.filter(nombre="Ajuste", afecta_stock=True).exists()
        )
        if form.is_valid():
            try:
                resultado = registrar_movimiento_stock(
                    inventario_id=form.cleaned_data["inventario"].pk,
                    producto_id=form.cleaned_data["producto"].pk,
                    tipo="Ajuste",
                    cantidad=form.cleaned_data["cantidad"],
                    motivo=form.cleaned_data["motivo"],
                    observacion=form.cleaned_data["observacion"],
                    usuario=request.user,
                )
            except MovimientoStockError as exc:
                form.add_error(None, str(exc))
            except DatabaseError:
                logger.exception("Error registrando ajuste de stock")
                form.add_error(
                    None,
                    "No se pudo registrar el ajuste. Comprueba la conexión y las tablas de MySQL.",
                )
            else:
                if resultado.movimiento is None:
                    messages.info(request, "El stock ya coincide con el conteo físico; no se registró ningún ajuste.")
                    return redirect("inventario:ajustes_stock")
                else:
                    _notificar_stock_bajo(
                        request,
                        resultado,
                        form.cleaned_data["producto"],
                        form.cleaned_data["inventario"],
                    )
                    messages.success(
                        request,
                        f"Ajuste registrado. Stock actualizado de "
                        f"{resultado.stock_anterior} a {resultado.stock_nuevo} unidades.",
                    )
                    return redirect("inventario:ajustes_stock")
    else:
        form = AjusteStockForm()
        configuracion_lista = (
            form.fields["inventario"].queryset.exists()
            and form.fields["producto"].queryset.exists()
            and TipoMovimiento.objects.filter(nombre="Ajuste", afecta_stock=True).exists()
        )

    return render(request, "inventario/ajustes_stock.html", {
        "form": form,
        "configuracion_lista": configuracion_lista,
    })


@login_required
def movimientos_historial(request):
    _verificar_permiso(request.user, "inventario.view_movimientoinventario")
    form = HistorialFiltroForm(request.GET)
    error = None
    page_obj = None
    total_movimientos = entradas = salidas = ajustes = None

    try:
        if form.is_valid():
            movimientos = MovimientoInventario.objects.all()
            producto = form.cleaned_data["producto"]
            tipo = form.cleaned_data["tipo"]
            motivo = form.cleaned_data["motivo"]
            desde = form.cleaned_data["desde"]
            hasta = form.cleaned_data["hasta"]

            if producto:
                movimientos = movimientos.filter(detalles__producto=producto)
            if tipo:
                movimientos = movimientos.filter(tipo_movimiento__nombre=tipo)
            if motivo:
                movimientos = movimientos.filter(motivo__icontains=motivo)
            if desde:
                fecha_desde = timezone.make_aware(
                    datetime.combine(desde, datetime.min.time())
                )
                movimientos = movimientos.filter(fecha__gte=fecha_desde)

            if hasta:
                fecha_hasta = timezone.make_aware(
                    datetime.combine(hasta + timedelta(days=1), datetime.min.time())
                )
                movimientos = movimientos.filter(fecha__lt=fecha_hasta)
            movimientos = movimientos.distinct()

            total_movimientos = movimientos.count()
            entradas = movimientos.filter(tipo_movimiento__nombre="Entrada").count()
            salidas = movimientos.filter(tipo_movimiento__nombre="Salida").count()
            ajustes = movimientos.filter(tipo_movimiento__nombre="Ajuste").count()

            detalles = DetalleMovimiento.objects.filter(movimiento__in=movimientos)
            if producto:
                detalles = detalles.filter(producto=producto)
            detalles = detalles.select_related(
                "producto",
                "movimiento__inventario",
                "movimiento__tipo_movimiento",
                "movimiento__usuario",
            ).order_by(
                "-movimiento__fecha_registro",
                "-movimiento__id_movimiento",
                "-id_detalle_movimiento",
            )
            page_obj = Paginator(detalles, 15).get_page(request.GET.get("page", 1))
    except DatabaseError:
        logger.exception("Error consultando el historial de movimientos")
        error = (
            "No se pudo consultar el historial. "
            "Comprueba la conexión y las tablas de MySQL."
        )

    filter_params = request.GET.copy()
    filter_params.pop("page", None)
    return render(request, "inventario/movimientos_historial.html", {
        "form": form,
        "error": error,
        "page_obj": page_obj,
        "total_movimientos": total_movimientos,
        "entradas": entradas,
        "salidas": salidas,
        "ajustes": ajustes,
        "filter_query": filter_params.urlencode(),
    })
 



