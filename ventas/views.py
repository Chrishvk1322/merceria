from django.shortcuts import render
from productos.models import Producto
from django.http import JsonResponse
from productos.models import Producto
from django.db.models import Q
import json
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from decimal import Decimal
from .models import Venta, DetalleVenta
from productos.models import Producto

# Create your views here.
def crear_venta(request):
    return render(request, 'ventas/crear_venta.html')

def buscar_productos(request):
    q = request.GET.get("q", "").strip()
    resultados = []

    if q:
        palabras = q.split()
        query = Q()
        for palabra in palabras:
            query &= Q(nombre__icontains=palabra) | Q(codigo__icontains=palabra) | Q(descripcion__icontains=palabra)

        productos = Producto.objects.filter(query).order_by('nombre')[:10]

        resultados = [
            {
                'id': p.id,
                'nombre': p.nombre,
                'codigo': p.codigo,
                'precio_unitario': float(p.precio_unitario),
                'precio_paquete': float(p.precio_paquete) if p.precio_paquete else None,
                'tiene_precio_paquete': bool(p.precio_paquete),
            }
            for p in productos
        ]

    return JsonResponse(resultados, safe=False)


@csrf_exempt
def registrar_venta(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            metodo_pago = data.get("metodo_pago")
            descuento = Decimal(data.get("descuento", 0))
            detalles = data.get("detalles", [])

            if not detalles:
                return JsonResponse({"error": "No hay productos en la venta."}, status=400)

            total = Decimal("0.00")
            venta = Venta.objects.create(
                metodo_pago=metodo_pago,
                total=Decimal("0.00"),  # provisional, se actualiza luego
                descuento=descuento,
                fecha=timezone.now()
            )

            for detalle in detalles:
                producto_id = detalle.get("producto_id")
                cantidad = int(detalle.get("cantidad", 0))
                vendido_por_paquete = detalle.get("vendido_por_paquete", False)
                precio_unitario = Decimal(detalle.get("precio_unitario"))

                producto = Producto.objects.get(id=producto_id)

                # Validar stock
                cantidad_total = cantidad * producto.unidades_por_paquete if vendido_por_paquete else cantidad
                if cantidad_total > producto.stock:
                    venta.delete()
                    return JsonResponse({"error": f"No hay stock suficiente de {producto.nombre}. Stock actual: {producto.stock}"}, status=400)

                # Actualizar stock
                producto.stock -= cantidad_total
                producto.save()

                subtotal = precio_unitario * cantidad
                total += subtotal

                DetalleVenta.objects.create(
                    venta=venta,
                    producto=producto,
                    cantidad=cantidad,
                    vendido_por_paquete=vendido_por_paquete,
                    precio_unitario=precio_unitario,
                    subtotal=subtotal
                )

            # Actualizar total final de la venta
            venta.total = total
            venta.save()

            return JsonResponse({"venta_id": venta.id})
        
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)

    return JsonResponse({"error": "Método no permitido"}, status=405)