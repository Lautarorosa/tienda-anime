from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),

    # App principal
    path("", include("tienda.urls")),

    # Autenticación (login, logout, password reset, etc.)
    path("accounts/", include("django.contrib.auth.urls")),
]

# Para servir imágenes en desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
