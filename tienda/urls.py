from django.urls import path
from . import views
from . import views

urlpatterns = [
    path("contacto/", views.contacto, name="contacto"),
]

urlpatterns = [
     path("contacto/", views.contacto, name="contacto"),
    # =========================
    # HOME
    # =========================
    path("", views.index, name="index"),

    # =========================
    # TIENDA (Catálogo completo)
    # =========================
    path("tienda/", views.tienda, name="tienda"),

    # =========================
    # PRODUCTO
    # =========================
    path("producto/<int:id>/", views.producto, name="producto"),

    # =========================
    # CARRITO
    # =========================
    path("carrito/", views.ver_carrito, name="ver_carrito"),
    path("carrito/agregar/<int:id>/", views.agregar_al_carrito, name="agregar_al_carrito"),
    path("carrito/quitar/<int:id>/", views.quitar_del_carrito, name="quitar_del_carrito"),
    path("carrito/confirmar/", views.registrar_venta, name="registrar_venta"),

    # =========================
    # CHECKOUT
    # =========================
    path("checkout/", views.checkout, name="checkout"),

    # =========================
    # HISTORIAL DE COMPRAS
    # =========================
    path("mis-compras/", views.mis_compras, name="mis_compras"),
    path("mis-compras/<int:id>/", views.detalle_compra, name="detalle_compra"),
]
