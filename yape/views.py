import os
from django.http import JsonResponse
from google.oauth2 import service_account
from googleapiclient.discovery import build
from django.utils.timezone import now
from django.conf import settings
from django.shortcuts import render
from datetime import datetime

def obtener_todos_yapeos():
    """Lee todos los pagos registrados en la hoja de Google Sheets"""
    ruta_credenciales = str(settings.GOOGLE_CREDENTIALS_PATH)

    creds = service_account.Credentials.from_service_account_file(
        ruta_credenciales,
        scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"]
    )

    SPREADSHEET_ID = settings.GOOGLE_SHEET_ID
    RANGO = 'A:C'  # columnas: fecha, nombre, monto

    service = build('sheets', 'v4', credentials=creds)
    sheet = service.spreadsheets().values().get(
        spreadsheetId=SPREADSHEET_ID,
        range=RANGO
    ).execute()
    valores = sheet.get('values', [])

    pagos = []
    if len(valores) > 1:  # primera fila es cabecera
        for fila in valores[1:]:
            pagos.append({
                "Fecha": fila[0] if len(fila) > 0 else "",
                "Nombre": fila[1] if len(fila) > 1 else "",
                "Monto": fila[2] if len(fila) > 2 else "",
            })
    return pagos


def listar_yapeos(request):
    try:
        pagos = obtener_todos_yapeos()

        # Ordenar de más reciente a más antiguo según la columna Fecha
        def parse_fecha(fecha_str):
            try:
                return datetime.strptime(fecha_str, "%d/%m/%Y %H:%M:%S")
            except ValueError:
                try:
                    return datetime.strptime(fecha_str, "%d/%m/%Y %H:%M")
                except:
                    return datetime.min

        pagos.sort(key=lambda p: parse_fecha(p["Fecha"]), reverse=True)

        return render(request, "yape/listar.html", {"pagos": pagos})

    except Exception as e:
        return render(request, "yape/listar.html", {"error": str(e)})


def listar_yapeos_api(request):
    """Devuelve los pagos como JSON (para el fetch cada 3 segundos)"""
    try:
        pagos = obtener_todos_yapeos()

        # Ordenar también aquí para que sea consistente
        def parse_fecha(fecha_str):
            try:
                return datetime.strptime(fecha_str, "%d/%m/%Y %H:%M:%S")
            except ValueError:
                try:
                    return datetime.strptime(fecha_str, "%d/%m/%Y %H:%M")
                except:
                    return datetime.min

        pagos.sort(key=lambda p: parse_fecha(p["Fecha"]), reverse=True)

        return JsonResponse({"pagos": pagos})
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)