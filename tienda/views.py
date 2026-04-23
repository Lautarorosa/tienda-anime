from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Producto, Carrito, ItemCarrito, Venta, ItemVenta


# =========================
# HOME (Destacados)
# =========================
def index(request):

    if request.user.is_authenticated:
        Carrito.objects.get_or_create(usuario=request.user)

    # Mostrar solo productos disponibles (máximo 6)
    productos = Producto.objects.filter(stock__gt=0)[:6]

    return render(request, "tienda/home.html", {
        "productos": productos
    })


# =========================
# TIENDA (Catálogo completo)
# =========================
def tienda(request):

    anime_filtro = request.GET.get("anime")
    busqueda = request.GET.get("q")

    productos_lista = Producto.objects.all()

    # 🔎 Búsqueda por nombre
    if busqueda:
        productos_lista = productos_lista.filter(
            nombre__icontains=busqueda
        )

    # 🎌 Filtro por anime
    if anime_filtro:
        productos_lista = productos_lista.filter(
            anime__iexact=anime_filtro
        )

    # 📄 PAGINACIÓN
    paginator = Paginator(productos_lista, 8)
    page_number = request.GET.get("page")
    productos = paginator.get_page(page_number)

    # Lista única de animes
    animes = (
        Producto.objects
        .values_list("anime", flat=True)
        .distinct()
    )

    return render(request, "tienda/index.html", {
        "productos": productos,
        "animes": animes,
        "anime_seleccionado": anime_filtro,
        "busqueda": busqueda
    })


# =========================
# PRODUCTO
# =========================
def producto(request, id):
    producto = get_object_or_404(Producto, id=id)
    return render(request, "tienda/producto.html", {
        "producto": producto
    })


# =========================
# AGREGAR AL CARRITO
# =========================
@login_required
def agregar_al_carrito(request, id):

    if request.method != "POST":
        return redirect("producto", id=id)

    producto = get_object_or_404(Producto, id=id)

    if producto.stock <= 0:
        messages.error(request, "Producto sin stock disponible.")
        return redirect("producto", id=id)

    carrito, _ = Carrito.objects.get_or_create(usuario=request.user)

    item, creado = ItemCarrito.objects.get_or_create(
        carrito=carrito,
        producto=producto,
        defaults={"cantidad": 1}
    )

    if not creado:
        if item.cantidad >= producto.stock:
            messages.error(request, "No puedes agregar más unidades que el stock disponible.")
            return redirect("ver_carrito")

        item.cantidad += 1
        item.save()

    messages.success(request, "Producto agregado al carrito.")
    return redirect("ver_carrito")


# =========================
# QUITAR DEL CARRITO
# =========================
@login_required
def quitar_del_carrito(request, id):

    if request.method != "POST":
        return redirect("ver_carrito")

    carrito = get_object_or_404(Carrito, usuario=request.user)
    item = get_object_or_404(ItemCarrito, carrito=carrito, producto_id=id)

    item.delete()

    messages.success(request, "Producto eliminado del carrito.")
    return redirect("ver_carrito")


# =========================
# VER CARRITO
# =========================
@login_required
def ver_carrito(request):
    carrito, _ = Carrito.objects.get_or_create(usuario=request.user)

    carrito = Carrito.objects.prefetch_related(
        "items__producto"
    ).get(usuario=request.user)

    return render(request, "tienda/carrito.html", {
        "carrito": carrito
    })


# =========================
# CHECKOUT
# =========================
@login_required
def checkout(request):
    carrito = get_object_or_404(Carrito, usuario=request.user)

    if not carrito.items.exists():
        messages.warning(request, "Tu carrito está vacío.")
        return redirect("ver_carrito")

    return render(request, "tienda/checkout.html", {
        "carrito": carrito
    })


# =========================
# REGISTRAR VENTA (CARRITO + DIRECTO)
# =========================
@login_required
@transaction.atomic
def registrar_venta(request):

    if request.method != "POST":
        return redirect("ver_carrito")

    metodo = request.POST.get("metodo")

    if metodo not in dict(Venta.METODOS_PAGO):
        messages.error(request, "Método de pago inválido.")
        return redirect("checkout")

    modo = request.POST.get("modo")

    # 🔵 COMPRA DIRECTA
    if modo == "directo":

        producto_id = request.POST.get("producto_id")
        cantidad = int(request.POST.get("cantidad", 1))

        producto = get_object_or_404(Producto, id=producto_id)

        if cantidad <= 0:
            messages.error(request, "Cantidad inválida.")
            return redirect("producto", id=producto.id)

        if cantidad > producto.stock:
            messages.error(request, "No hay stock suficiente.")
            return redirect("producto", id=producto.id)

        total = producto.precio_final * cantidad

        venta = Venta.objects.create(
            usuario=request.user,
            total=total,
            metodo_pago=metodo
        )

        ItemVenta.objects.create(
            venta=venta,
            producto=producto,
            precio_unitario=producto.precio_final,
            cantidad=cantidad
        )

        producto.stock -= cantidad
        producto.save()

        messages.success(
            request,
            "Su compra ha sido realizada con éxito. ¡Gracias por confiar en Anime Core!"
        )

        return render(request, "tienda/compra_exitosa.html", {
            "venta": venta
        })

    # 🔵 COMPRA DESDE CARRITO
    carrito = get_object_or_404(Carrito, usuario=request.user)

    if not carrito.items.exists():
        messages.warning(request, "Tu carrito está vacío.")
        return redirect("ver_carrito")

    for item in carrito.items.select_for_update():
        if item.cantidad > item.producto.stock:
            messages.error(
                request,
                f"No hay stock suficiente para {item.producto.nombre}."
            )
            return redirect("ver_carrito")

    total = sum(item.subtotal() for item in carrito.items.all())

    venta = Venta.objects.create(
        usuario=request.user,
        total=total,
        metodo_pago=metodo
    )

    for item in carrito.items.all():
        ItemVenta.objects.create(
            venta=venta,
            producto=item.producto,
            precio_unitario=item.producto.precio_final,
            cantidad=item.cantidad
        )

        item.producto.stock -= item.cantidad
        item.producto.save()

    carrito.items.all().delete()

    messages.success(
        request,
        "Su compra ha sido realizada con éxito. ¡Gracias por confiar en Anime Core!"
    )

    return render(request, "tienda/compra_exitosa.html", {
        "venta": venta
    })


# =========================
# HISTORIAL
# =========================
@login_required
def mis_compras(request):

    ventas = (
        Venta.objects
        .filter(usuario=request.user)
        .prefetch_related("items__producto")
        .order_by("-fecha")
    )

    return render(request, "tienda/mis_compras.html", {
        "ventas": ventas
    })


@login_required
def detalle_compra(request, id):
    venta = get_object_or_404(Venta, id=id, usuario=request.user)

    venta = Venta.objects.prefetch_related(
        "items__producto"
    ).get(id=id, usuario=request.user)

    return render(request, "tienda/detalle_compra.html", {
        "venta": venta
    })
from django.shortcuts import render

def contacto(request):
    if request.method == "POST":
        # No hace falta guardar nada para el proyecto
        return render(request, "tienda/contacto.html", {
            "enviado": True
        })
from django.shortcuts import render

def contacto(request):
    return render(request, "tienda/contacto.html")