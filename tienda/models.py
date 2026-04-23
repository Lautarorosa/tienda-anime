from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError


class Categoria(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    nombre = models.CharField(max_length=200)
    anime = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)

    precio = models.DecimalField(max_digits=10, decimal_places=2)
    descuento = models.PositiveIntegerField(default=0)

    imagen = models.CharField(max_length=200)

    altura_cm = models.PositiveIntegerField(null=True, blank=True)
    material = models.CharField(max_length=100, blank=True)
    pintado_a_mano = models.BooleanField(default=True)
    incluye_caja = models.BooleanField(default=True)

    stock = models.PositiveIntegerField(default=0)

    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE)


    def clean(self):
        if self.stock < 0:
            raise ValidationError("El stock no puede ser negativo")

    @property
    def tiene_descuento(self):
        return self.descuento > 0

    @property
    def precio_final(self):
        if self.tiene_descuento:
            return self.precio - (self.precio * self.descuento / 100)
        return self.precio

    def __str__(self):
        return self.nombre


class Carrito(models.Model):
    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="carrito"
    )

    def total(self):
        return sum(item.subtotal() for item in self.items.all())


class ItemCarrito(models.Model):
    carrito = models.ForeignKey(
        Carrito,
        related_name="items",
        on_delete=models.CASCADE
    )
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)

    def subtotal(self):
        return self.producto.precio_final * self.cantidad


class Venta(models.Model):
    METODOS_PAGO = [
        ("transferencia", "Transferencia bancaria"),
        ("paypal", "PayPal"),
        ("efectivo", "Efectivo en tienda"),
        ("crypto", "Criptomonedas"),
    ]

    ESTADOS = [
        ("pendiente", "Pendiente"),
        ("pagado", "Pagado"),
        ("cancelado", "Cancelado"),
        ("entregado", "Entregado"),
    ]

    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    fecha = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    metodo_pago = models.CharField(max_length=30, choices=METODOS_PAGO)
    estado = models.CharField(max_length=20, choices=ESTADOS, default="pendiente")

    def clean(self):
        if self.total <= 0:
            raise ValidationError("Una venta no puede tener total 0")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Venta #{self.id} - {self.usuario} - {self.estado}"


class ItemVenta(models.Model):
    venta = models.ForeignKey(
        Venta,
        related_name="items",
        on_delete=models.CASCADE
    )
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    cantidad = models.PositiveIntegerField()

    def subtotal(self):
        return self.precio_unitario * self.cantidad
