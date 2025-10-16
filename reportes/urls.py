from django.urls import path
from . import views

app_name = 'reportes'

urlpatterns = [
    path('ventas/', views.reporte_ventas, name='reporte_ventas'),
    path('historial/', views.historial_ventas, name='historial'),
    path('ventas/<int:venta_id>/', views.detalle_venta, name='detalle_venta'),
    path('reposiciones/', views.historial_reposiciones, name='reposiciones'),
    path('reposiciones/<str:fecha_str>/', views.detalle_reposicion_por_fecha, name='detalle_reposicion'),
    path('cambiar-producto/<int:detalle_id>', views.cambiar_producto, name='cambiar_producto'),
]