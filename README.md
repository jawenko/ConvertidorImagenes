# Convertidor de imágenes de portafolio

Aplicación de escritorio para convertir una o varias imágenes a WebP o PNG. Los originales no se modifican.

## Requisitos

- Python 3.10 o posterior
- Pillow, la biblioteca que abre y guarda imágenes
- Tkinter (incluido normalmente en las instalaciones de Python para Windows)

## Instalación

Abre una terminal en esta carpeta y ejecuta:

```powershell
py -m pip install -r requirements.txt
```

## Uso

```powershell
py main.py
```

Añade imágenes, selecciona el formato y pulsa **Convertir imágenes**. Por defecto, los archivos se guardan en la carpeta `output` del proyecto; puedes elegir otra carpeta. El control **Tamaño** escala ancho y alto de forma proporcional: 100 % mantiene las dimensiones originales, mientras que 50 % reduce cada lado a la mitad. WebP permite ajustar la calidad; PNG conserva transparencia y se guarda sin pérdida. Si el nombre de salida ya existe, el programa añade un número para no sobrescribirlo.

## Personalización

El archivo `main.py` contiene comentarios en español. Los formatos de entrada están en `FORMATOS_ENTRADA`; los textos, el tamaño de la ventana y los controles se definen en `_crear_interfaz`; las opciones de guardado están en `_convertir`.

