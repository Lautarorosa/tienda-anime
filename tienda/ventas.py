from django.db import transaction
from django.core.exceptions import ValidationError
from .models import Venta, ItemVenta


@transaction.atomic
def procesar_venta(usuario, carrito, metodo_pago):
    if not carrito.items.exists():
        raise ValidationError("El carrito está vacío.")

    if metodo_pago not in dict(Venta.METODOS_PAGO):
        raise ValidationError("Método de pago inválido.")

    # Bloquear productos para evitar ventas simultáneas
    for item in carrito.items.select_for_update():
        if item.cantidad > item.producto.stock:
            raise ValidationError(
                f"No hay stock suficiente para {item.producto.nombre}."
            )

    total = sum(item.subtotal() for item in carrito.items.all())

    venta = Venta.objects.create(
        usuario=usuario,
        total=total,
        metodo_pago=metodo_pago
    )

    for item in carrito.items.all():
        ItemVenta.objects.create(
            venta=venta,
            producto=item.producto,
            precio_unitario=item.producto.precio_final,
            cantidad=item.cantidad
        )

        # Descontar stock
        item.producto.stock -= item.cantidad
        item.producto.save()

    carrito.items.all().delete()

    return venta
