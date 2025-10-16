from django.shortcuts import render
from ventas.models import Venta
from productos.models import Producto
from django.utils import timezone

# Create your views here.
def dashboard(request):
    hoy = timezone.localdate()
    ventas_hoy = Venta.objects.filter(fecha__date=hoy)
    total_ventas_dia = sum(venta.total_con_descuento() for venta in ventas_hoy)

    ventas_efectivo = ventas_hoy.filter(metodo_pago="efectivo")
    ventas_yape = ventas_hoy.filter(metodo_pago="yape")

    total_efectivo = sum(v.total_con_descuento() for v in ventas_efectivo)
    total_yape = sum(v.total_con_descuento() for v in ventas_yape)

    # --- Filtros ---
    umbral = request.GET.get("umbral", "2")  # por defecto 2
    marca = request.GET.get("marca", "")

    try:
        umbral = int(umbral)
    except ValueError:
        umbral = 2

    productos_bajo_stock = Producto.objects.filter(stock__lte=umbral)

    if marca:
        productos_bajo_stock = productos_bajo_stock.filter(marca__icontains=marca)

    productos_bajo_stock = productos_bajo_stock.order_by("stock")

    marcas_disponibles = Producto.objects.values_list("marca", flat=True).distinct().order_by("marca")

    context = {
        "fecha": hoy,
        "total_ventas_dia": total_ventas_dia,
        "productos_bajo_stock": productos_bajo_stock,
        "total_efectivo": total_efectivo,
        "total_yape": total_yape,
        "umbral": umbral,
        "marca": marca,
        "marcas_disponibles": marcas_disponibles,
    }

    return render(request, "core/dashboard.html", context)