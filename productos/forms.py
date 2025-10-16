from django import forms
from .models import Producto

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['nombre', 'tipo', 'marca', 'descripcion',  'ubicacion', 'stock', 'unidades_por_paquete', 'precio_unitario', 'precio_paquete', 'imagen', 'tiene_precio_paquete']
        
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': ''}),
            'tipo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': ''}),
            'marca': forms.TextInput(attrs={'class': 'form-control', 'placeholder': ''}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': ''}),
            'ubicacion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': ''}),
            'stock': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': ''}),
            'unidades_por_paquete': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': ''}),
            'precio_unitario': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': ''}),
            'precio_paquete': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'placeholder': ''}),
            'imagen': forms.ClearableFileInput(attrs={'class': 'form-control', 'placeholder': ''}),
            'tiene_precio_paquete': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

        def clean(self):
            cleaned_data = super().clean()
            tiene_paquete = cleaned_data.get('tiene_precio_paquete')

            if tiene_paquete:
                cantidad = cleaned_data.get('unidades_por_paquete')
                precio = cleaned_data.get('precio_paquete')

                if not cantidad:
                    self.add_error('unidades_por_paquete', 'Este campo es obligatorio si se vende por paquetes.')

                if not precio:
                    self.add_error('precio_paquete', 'Este campo es obligatorio si se vende por paquetes.')


class ProductoEditarForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['nombre', 'tipo', 'marca', 'precio_unitario', 'precio_paquete', 'descripcion',  'ubicacion']
        widgets = {
             'descripcion': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        instance = kwargs.get('instance')
        if instance and not instance.tiene_precio_paquete:
            self.fields.pop('precio_paquete')