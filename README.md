# Zunii Inventory App

Aplicación web full-stack desarrollada para la gestión interna de inventario de la tienda Zunii. Permite registrar prendas, calcular tallas automáticamente a partir de medidas manuales y generar descripciones listas para copiar y publicar en Instagram.

## Tecnologías utilizadas
* Python
* SQLite
* HTML / CSS / JavaScript

## Estructura del proyecto
* `main.py` / `app.py`: Lógica principal del servidor y rutas de la aplicación.
* `database.py`: Conexión y operaciones con la base de datos SQLite.
* `logic.py`: Reglas de negocio (cálculo automático de tallas y generación de texto para Instagram).
* `templates/`: Plantillas HTML de la interfaz.
* `static/`: Archivos estáticos (estilos, scripts e imágenes).
* `requirements.txt`: Listado de dependencias necesarias.

## Cómo ejecutarlo localmente

1. Instalar dependencias:

    pip install -r requirements.txt

2. Ejecutar la aplicación:

    python main.py