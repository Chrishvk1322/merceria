from django.shortcuts import render, redirect, get_object_or_404
from .models import Producto, MovimientoStock
from .forms import ProductoForm, ProductoEditarForm
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse

# Create your views here.
def lista_productos(request):
    query = request.GET.get('q', '')
    productos = Producto.objects.all()

    #Paginación
    paginator = Paginator(productos, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)


    return render(request, 'productos/lista_productos.html', {
        'page_obj': page_obj,
        'query': query,
    })


def registrar_producto(request):
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('productos:lista_productos')
    else:
        form = ProductoForm()

    return render(request, 'productos/registrar_producto.html', {'form': form})

def detalle_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    return render(request, 'productos/detalle_producto.html', {'producto': producto})

def editar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    mostrar_precio_paquete = producto.tiene_precio_paquete

    if request.method == 'POST':
        form = ProductoEditarForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            return redirect('productos:detalle_producto', pk=producto.pk)    
    else:
        form = ProductoEditarForm(instance=producto)

    return render(request, 'productos/editar_producto.html', {
        'form': form,
        'producto': producto,
        'mostrar_precio_paquete': mostrar_precio_paquete
        })

def agregar_stock(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == 'POST':
        try:
            cantidad = int(request.POST.get('cantidad'))
            if cantidad <= 0:
                messages.error(request, 'La cantidad debe ser mayor a cero.')
            else:
                producto.stock += cantidad
                producto.save()

                # Registro de movimiendo
                MovimientoStock.objects.create(
                    producto=producto,
                    cantidad=cantidad,
                    observacion="Ingreso de stock"
                )

                messages.success(request, f'Se agregaron {cantidad} unidades al stock de "{producto.nombre}".')
                return redirect('productos:detalle_producto', pk=producto.pk)
        except (ValueError, TypeError):
            messages.error(request, 'Cantidad inválida')

    return render(request, 'productos/agregar_stock.html', {'producto': producto})


def eliminar_producto(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == 'POST':
        producto.delete()
        messages.success(request, f'El producto "{producto.nombre}" ha sido eliminado correctamente.')
        return redirect('productos:lista_productos')
