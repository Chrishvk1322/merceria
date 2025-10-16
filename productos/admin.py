from django.contrib import admin
from .models import Producto, MovimientoStock

# Register your models here.
admin.site.register(Producto)
admin.site.register(MovimientoStock)
