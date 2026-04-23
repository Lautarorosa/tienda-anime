from django.contrib import admin
from django.utils.html import format_html
from .models import Producto, Categoria, Carrito, ItemCarrito, Venta, ItemVenta


# =====================================================
# CATEGORÍA
# =====================================================
@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre")
    search_fields = ("nombre",)
    ordering = ("nombre",)


# =====================================================
# PRODUCTO
# =====================================================
@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "preview_imagen",
        "nombre",
        "categoria",
        "precio",
        "descuento",
        "stock",
    )

    list_filter = (
        "categoria",
        "anime",
        "pintado_a_mano",
        "incluye_caja",
    )

    search_fields = ("nombre", "anime")
    list_editable = ("precio", "descuento", "stock")
    ordering = ("-id",)

    # 🔥 Organización por bloques
    fieldsets = (
        ("Información básica", {
            "fields": (
                "nombre",
                "anime",
                "categoria",
                "imagen",
            )
        }),

        ("Precio y stock", {
            "fields": (
                "precio",
                "descuento",
                "stock",
            )
        }),

        ("Descripción", {
            "fields": (
                "descripcion",
            )
        }),

        ("Detalles técnicos", {
            "fields": (
                "altura_cm",
                "material",
                "pintado_a_mano",
                "incluye_caja",
            )
        }),
    )

    # 🔥 Hace el textarea más grande
    formfield_overrides = {
        Producto._meta.get_field("descripcion").__class__: {
            "widget": admin.widgets.AdminTextareaWidget(attrs={
                "rows": 8,
                "cols": 80,
            })
        },
    }

    # 🔥 Mini preview de imagen en lista
    def preview_imagen(self, obj):
        if obj.imagen:
            return format_html(
                '<img src="/static/tienda/imagenes/{}" width="50" style="border-radius:6px;" />',
                obj.imagen
            )
        return "-"
    preview_imagen.short_description = "Imagen"


# =====================================================
# CARRITO
# =====================================================
class ItemCarritoInline(admin.TabularInline):
    model = ItemCarrito
    extra = 0


@admin.register(Carrito)
class CarritoAdmin(admin.ModelAdmin):
    list_display = ("id", "usuario")
    inlines = [ItemCarritoInline]


# =====================================================
# VENTA
# =====================================================
class ItemVentaInline(admin.TabularInline):
    model = ItemVenta
    extra = 0
    readonly_fields = ("producto", "precio_unitario", "cantidad")


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "usuario",
        "total",
        "metodo_pago",
        "estado",
        "fecha",
    )

    list_filter = ("estado", "metodo_pago", "fecha")
    search_fields = ("usuario__username",)
    ordering = ("-fecha",)
    readonly_fields = ("usuario", "total", "fecha")
    inlines = [ItemVentaInline]