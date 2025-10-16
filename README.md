# Mercería - Sistema de Venta e Inventario

Este es un sistema de punto de venta (POS) y gestión de inventario desarrollado con Django, diseñado para una mercería.

## Características

*   Gestión de Productos (CRUD)
*   Control de Inventario (Stock)
*   Registro de Ventas
*   Reportes de Ventas e Historial
*   Integración con Yape para pagos

## Prerrequisitos

Asegúrate de tener instalado Python 3 en tu sistema.

## Instalación y Puesta en Marcha

Sigue estos pasos para configurar el entorno de desarrollo local.

1.  **Clonar el repositorio:**
    ```bash
    git clone <URL-DEL-REPOSITORIO>
    cd merceria
    ```

2.  **Crear y activar un entorno virtual:**

    *   En Windows:
        ```bash
        python -m venv venv
        venv\Scripts\activate
        ```
    *   En macOS/Linux:
        ```bash
        python3 -m venv venv
        source venv/bin/activate
        ```

3.  **Instalar las dependencias:**
    Asegúrate de que tu entorno virtual esté activado y luego ejecuta:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configurar las variables de entorno:**
    Crea un archivo llamado `.env` en la raíz del proyecto (al mismo nivel que `manage.py`). Este archivo no debe ser subido al repositorio.

    Añade la siguiente línea al archivo `.env`, reemplazando `<TU_GOOGLE_SHEET_ID>` con tu ID real:
    ```
    GOOGLE_SHEET_ID=<TU_GOOGLE_SHEET_ID>
    ```
    Además, asegúrate de tener tu archivo `credentials.json` en la raíz del proyecto.

5.  **Aplicar las migraciones de la base de datos:**
    Este comando creará la base de datos `db.sqlite3` y la estructura de tablas necesaria.
    ```bash
    python manage.py migrate
    ```

6.  **Crear un superusuario:**
    Esto te permitirá acceder al panel de administración de Django (`/admin`).
    ```bash
    python manage.py createsuperuser
    ```
    Sigue las instrucciones para crear tu usuario y contraseña.

7.  **Ejecutar el servidor de desarrollo:**
    ```bash
    python manage.py runserver
    ```

8.  **Acceder a la aplicación:**
    Abre tu navegador web y ve a `http://127.0.0.1:8000`.

¡Y eso es todo! El proyecto debería estar funcionando en tu máquina local.