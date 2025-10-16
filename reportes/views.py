from django.shortcuts import render
from ventas.models import Venta
from django.utils import timezone
from datetime import timedelta
import calendar
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.utils.dateparse import parse_date
from django.db.models.functions import TruncDate
from django.db.models import Sum
from productos.models import MovimientoStock

from django.contrib import messages
from ventas.models import DetalleVenta, CambioProducto, Producto
from ventas.forms import CambioProductoForm



# Create your views here.
def historial_ventas(request):
    ventas = Venta.objects.order_by('-fecha')

    # Filtro por fecha
    fecha_inicio = request.GET.get('fecha_inicio')
    fecha_fin = request.GET.get('fecha_fin')

    if fecha_inicio:
        ventas = ventas.filter(fecha__date__gte=parse_date(fecha_inicio))
    if fecha_fin:
        ventas = ventas.filter(fecha__date__lte=parse_date(fecha_fin))

    # Paginación
    paginator = Paginator(ventas, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'fecha_inicio': fecha_inicio or '',
        'fecha_fin': fecha_fin or '',
    }

    return render(request, 'reportes/historial.html', context)

def reporte_ventas(request):
    filtro = request.GET.get('filtro', 'hoy')

    hoy = timezone.localdate()
    ventas = Venta.objects.all()

    if filtro == 'hoy':
        ventas = ventas.filter(fecha__date=hoy)
    elif filtro == 'semana':
        inicio_semana = hoy - timedelta(days=hoy.weekday())
        fin_semana = inicio_semana + timedelta(days=6)
        ventas = ventas.filter(fecha__date__range=[inicio_semana, fin_semana])
    elif filtro == 'mes':
        inicio_mes = hoy.replace(day=1)
        ultimo_dia = calendar.monthrange(hoy.year, hoy.month)[1]
        fin_mes = hoy.replace(day=ultimo_dia)
        ventas = ventas.filter(fecha__date__range=[inicio_mes,fin_mes])

    total_ventas = sum(v.total_con_descuento() for v in ventas)

    return render(request, 'reportes/reporte_ventas.html', {
        'ventas': ventas,
        'filtro': filtro,
        'total_ventas': total_ventas,
    })

def detalle_venta(request, venta_id):
    venta = get_object_or_404(Venta, id=venta_id)
    detalles = venta.detalles.select_related('producto')

    ahora = timezone.now()
    limite = venta.fecha + timedelta(hours=48)

    for detalle in detalles:
        detalle.puede_cambiar = ahora <= limite

    return render(request, 'reportes/detalle_venta.html',{
        'venta': venta,
        'detalles': detalles,
    })

def historial_reposiciones(request):
    fechas = (
        MovimientoStock.objects
        .filter(cantidad__gt=0)
        .annotate(fecha_solo_dia=TruncDate('fecha'))
        .values('fecha_solo_dia')
        .annotate(total=Sum('cantidad'))
        .order_by('-fecha_solo_dia')
    )

    paginator = Paginator(fechas, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'reportes/historial_reposiciones.html', {'page_obj': page_obj})

def detalle_reposicion_por_fecha(request, fecha_str):
    fecha = parse_date(fecha_str)
    movimientos = MovimientoStock.objects.filter(
        cantidad__gt=0,
        fecha__date=fecha
    ).select_related('producto')

    return render(request, 'reportes/detalle_reposicion.html', {
        'fecha': fecha,
        'movimientos': movimientos
    })


def cambiar_producto(request, detalle_id):
    detalle = get_object_or_404(DetalleVenta, id=detalle_id)
    venta = detalle.venta

    limite = venta.fecha + timedelta(hours=48)
    if timezone.now() > limite:
        messages.error(request, "Ya han pasado más de 48 horas desde la venta. No se puede realizar el cambio.")
        return redirect('reportes:detalle_venta', venta.id)

    if request.method == 'POST':
        form = CambioProductoForm(request.POST)
        form.fields['nuevo_producto'].queryset = Producto.objects.all()

        if form.is_valid():
            try:
                producto_id = int(request.POST.get("nuevo_producto"))
                nuevo_producto = Producto.objects.get(id=producto_id)
            except (TypeError, ValueError, Producto.DoesNotExist):
                messages.error(request, "Producto seleccionado no es válido.")
                return render(request, 'reportes/cambiar_producto.html', {'form': form, 'detalle': detalle})

            vendido_por_paquete = form.cleaned_data['vendido_por_paquete']
            cantidad = form.cleaned_data['cantidad']

            unidades_nuevo = cantidad * nuevo_producto.unidades_por_paquete if vendido_por_paquete else cantidad
            unidades_original = detalle.cantidad * detalle.producto.unidades_por_paquete if detalle.vendido_por_paquete else detalle.cantidad

            if unidades_nuevo > nuevo_producto.stock:
                messages.error(request, f"No hay stock suficiente del nuevo producto ({nuevo_producto.nombre}).")
                return render(request, 'reportes/cambiar_producto.html', {
                    'form': form,
                    'detalle': detalle,
                    'error_stock': f"No hay stock suficiente de {nuevo_producto.nombre}. Stock actual: {nuevo_producto.stock}",
                    'producto_seleccionado': {
                        'id': nuevo_producto.id,
                        'nombre': nuevo_producto.nombre
                    }
                })

            # Reponer stock del producto original
            detalle.producto.stock += unidades_original
            detalle.producto.save()

            # Descontar stock del nuevo producto
            nuevo_producto.stock -= unidades_nuevo
            nuevo_producto.save()

            # Guardar información del nuevo producto
            precio_unitario_nuevo = nuevo_producto.precio_paquete if vendido_por_paquete else nuevo_producto.precio_unitario
            subtotal_nuevo = precio_unitario_nuevo * cantidad

            # Registrar el cambio
            CambioProducto.objects.create(
                detalle_original=detalle,
                producto_nuevo=nuevo_producto,
                cantidad_nueva=cantidad,
                vendido_por_paquete_nuevo=vendido_por_paquete,
                precio_unitario_nuevo=precio_unitario_nuevo,
                subtotal_nuevo=subtotal_nuevo,
            )

            # Actualizar detalle de venta
            detalle.producto = nuevo_producto
            detalle.vendido_por_paquete = vendido_por_paquete
            detalle.cantidad = cantidad
            detalle.precio_unitario = precio_unitario_nuevo
            detalle.subtotal = subtotal_nuevo
            detalle.save()

            # Actualizar total de la venta
            venta.total = sum(d.subtotal for d in venta.detalles.all())
            venta.save()

            messages.success(request, "Cambio realizado correctamente.")
            return redirect('reportes:detalle_venta', venta.id)

    else:
        form = CambioProductoForm(initial={
            'nuevo_producto': detalle.producto.id,
            'cantidad': detalle.cantidad,
            'vendido_por_paquete': detalle.vendido_por_paquete
        })

    return render(request, 'reportes/cambiar_producto.html', {
        'form': form,
        'detalle': detalle
    })