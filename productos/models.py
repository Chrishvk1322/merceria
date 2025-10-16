from django.db import models
from django.utils import timezone

# Create your models here.
class Producto(models.Model):
    codigo = models.CharField(max_length=10, blank=True, null=True, unique=True)
    nombre = models.CharField(max_length=100)
    tipo = models.CharField(max_length=50)
    marca = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)
    ubicacion = models.CharField(max_length=100, blank=True, null=True)
    stock= models.PositiveIntegerField()

    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    # Para paquetes
    tiene_precio_paquete = models.BooleanField(default=False)
    unidades_por_paquete = models.PositiveIntegerField(blank=True, null=True)
    precio_paquete = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    imagen = models.ImageField(upload_to='productos/', blank=True, null=True)

    def __str__(self):
        return self.nombre
    
    def stock_en_paquetes_y_unidades(self):
        # Retorna el stock como paquetes + unidades si aplica.
        if self.tiene_precio_paquete and self.unidades_por_paquete:
            paquetes = self.stock // self.unidades_por_paquete
            unidades = self.stock % self.unidades_por_paquete
            return f'{paquetes} paquete(s) y {unidades} unidad(es)'
        return f'{self.stock} unidad(es)'
    
    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        if is_new and not self.codigo:
            self.codigo = f'P{self.pk:04d}'
            super().save(update_fields=['codigo'])
    
class MovimientoStock(models.Model):
    producto = models.ForeignKey('Producto', on_delete=models.CASCADE, related_name='movimientos')
    cantidad = models.IntegerField()  # Positivo = ingreso, Negativo = retiro
    fecha = models.DateTimeField(default=timezone.now)
    observacion = models.CharField(max_length=200, blank=True, null=True)

    def __str__(self):
        return f'{self.cantidad:+} unidades de {self.producto.nombre} el {self.fecha.strftime('%Y-%m-%d %H:%M')}'