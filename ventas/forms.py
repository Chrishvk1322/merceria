from django import forms
from .models import DetalleVenta, Producto

class CambioProductoForm(forms.Form):
    nuevo_producto = forms.ModelChoiceField(queryset=Producto.objects.all(), label="Nuevo producto")
    vendido_por_paquete = forms.BooleanField(required=False, label="¿Por paquete?")
    cantidad = forms.IntegerField(min_value=1, label="Cantidad")
