from django.urls import path
from . import views

app_name = 'productos'

urlpatterns = [
    path('', views.lista_productos, name='lista_productos'),
    path('registrar/', views.registrar_producto, name='registrar_producto'),
    path('<int:pk>', views.detalle_producto, name='detalle_producto'),
    path('<int:pk>/editar/', views.editar_producto, name='editar_producto'),
    path('<int:pk>/agregar-stock/', views.agregar_stock, name='agregar_stock'),
    path('<int:pk>/eliminar/', views.eliminar_producto, name='eliminar_producto'),
]