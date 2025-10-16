from django.db import models
from productos.models import Producto
from django.utils import timezone
from decimal import Decimal

# Create your models here.
class Venta(models.Model):
    METODO_PAGO_CHOICES = [
        ('efectivo', 'Efectivo'),
        ('yape', 'Yape'),
    ]

    fecha = models.DateTimeField(default=timezone.now)
    metodo_pago = models.CharField(max_length=20, choices=METODO_PAGO_CHOICES)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    descuento = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def total_con_descuento(self):
        return max(self.total - self.descuento, Decimal('0.00'))

    def __str__(self):
        return f'Venta #{self.id} - {self.fecha.strftime('%d/%m/%Y %H:%M')}'
    
class DetalleVenta(models.Model):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)

    cantidad = models.PositiveIntegerField()
    vendido_por_paquete = models.BooleanField(default=False)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        tipo = "paquete" if self.vendido_por_paquete else "unidad"
        return f"{self.cantidad} x {self.producto.nombre})"
    
    
class CambioProducto(models.Model):
    detalle_original = models.ForeignKey(DetalleVenta, on_delete=models.CASCADE, related_name='cambios')
    producto_nuevo = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad_nueva = models.PositiveIntegerField()
    vendido_por_paquete_nuevo = models.BooleanField(default=False)
    precio_unitario_nuevo = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal_nuevo = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_cambio = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cambio en venta #{self.detalle_original.venta.id}"