from django.urls import path
from . import views

app_name = 'ventas'

urlpatterns = [
    path('nueva/', views.crear_venta, name='crear_venta'),
    path('buscar-productos/', views.buscar_productos, name='buscar_productos'),
    path('registrar/', views.registrar_venta, name='registrar_venta'),
]