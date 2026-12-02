"""Convertidor sencillo de imágenes para preparar archivos de portafolio.

Interfaz hecha con Tkinter y conversiones gestionadas por Pillow.
"""

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageOps, UnidentifiedImageError


# Formatos de entrada que Pillow puede abrir y que tienen sentido para este flujo.
FORMATOS_ENTRADA = (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff", ".gif")


class ConvertidorImagenes:
    """Ventana principal; cada método gestiona una parte pequeña de la interfaz."""

    def __init__(self, ventana: tk.Tk) -> None:
        self.ventana = ventana
        self.ventana.title("Convertidor de imágenes de portafolio")
        self.ventana.geometry("650x520")
        self.ventana.minsize(560, 400)

        self.archivos: list[Path] = []
        # Guarda por defecto en output, junto a este archivo, y crea la carpeta si falta.
        carpeta_predeterminada = Path(__file__).resolve().parent / "output"
        carpeta_predeterminada.mkdir(exist_ok=True)
        self.carpeta_salida = tk.StringVar(value=str(carpeta_predeterminada))
        self.porcentaje_tamano = tk.IntVar(value=100)
        self.formato_salida = tk.StringVar(value="WEBP")
        self.calidad_webp = tk.IntVar(value=85)
        self.estado = tk.StringVar(value="Agrega una o más imágenes para comenzar.")

        self._crear_interfaz()

    def _crear_interfaz(self) -> None:
        """Construye los controles. Los textos aquí se pueden cambiar fácilmente."""
        marco = ttk.Frame(self.ventana, padding=18)
        marco.pack(fill="both", expand=True)

        ttk.Label(marco, text="Convertidor de imágenes", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        ttk.Label(marco, text="Prepara imágenes de portafolio en formato WebP o PNG.").pack(anchor="w", pady=(2, 14))

        fila_botones = ttk.Frame(marco)
        fila_botones.pack(fill="x", pady=(0, 8))
        ttk.Button(fila_botones, text="Añadir imágenes…", command=self._elegir_imagenes).pack(side="left")
        ttk.Button(fila_botones, text="Quitar selección", command=self._quitar_seleccion).pack(side="left", padx=8)
        ttk.Button(fila_botones, text="Vaciar lista", command=self._vaciar_lista).pack(side="left")

        # La lista permite revisar qué archivos se procesarán antes de convertirlos.
        self.lista = tk.Listbox(marco, height=9, selectmode="extended", activestyle="dotbox")
        self.lista.pack(fill="both", expand=True)

        fila_formato = ttk.Frame(marco)
        fila_formato.pack(fill="x", pady=(12, 6))
        ttk.Label(fila_formato, text="Formato de salida:").pack(side="left")
        selector = ttk.Combobox(fila_formato, textvariable=self.formato_salida, values=("WEBP", "PNG"), state="readonly", width=10)
        selector.pack(side="left", padx=8)
        selector.bind("<<ComboboxSelected>>", self._actualizar_calidad)

        self.marco_calidad = ttk.Frame(marco)
        self.marco_calidad.pack(fill="x", pady=4)
        ttk.Label(self.marco_calidad, text="Calidad WebP:").pack(side="left")
        self.control_calidad = ttk.Scale(self.marco_calidad, from_=50, to=100, variable=self.calidad_webp, command=self._mostrar_calidad)
        self.control_calidad.pack(side="left", fill="x", expand=True, padx=8)
        self.etiqueta_calidad = ttk.Label(self.marco_calidad, text="85", width=4)
        self.etiqueta_calidad.pack(side="left")

        fila_carpeta = ttk.Frame(marco)
        fila_carpeta.pack(fill="x", pady=(8, 6))
        ttk.Label(fila_carpeta, text="Guardar en:").pack(side="left")
        self.etiqueta_carpeta = ttk.Label(fila_carpeta, text=self.carpeta_salida.get(), foreground="#555")
        self.etiqueta_carpeta.pack(side="left", padx=8, fill="x", expand=True)
        ttk.Button(fila_carpeta, text="Elegir…", command=self._elegir_carpeta).pack(side="right")

        # El porcentaje escala ancho y alto por igual, conservando la proporción.
        fila_tamano = ttk.Frame(marco)
        fila_tamano.pack(fill="x", pady=(8, 2))
        ttk.Label(fila_tamano, text="Tamaño:").pack(side="left")
        ttk.Scale(fila_tamano, from_=10, to=200, variable=self.porcentaje_tamano, command=self._mostrar_tamano).pack(side="left", fill="x", expand=True, padx=8)
        self.etiqueta_tamano = ttk.Label(fila_tamano, text="100 %", width=7)
        self.etiqueta_tamano.pack(side="left")

        ttk.Button(marco, text="Convertir imágenes", command=self._convertir).pack(fill="x", pady=(8, 6))
        ttk.Label(marco, textvariable=self.estado, wraplength=600).pack(anchor="w", pady=(4, 0))

        self._actualizar_calidad()

    def _elegir_imagenes(self) -> None:
        """Abre el selector de archivos y agrega imágenes sin duplicarlas."""
        rutas = filedialog.askopenfilenames(
            title="Selecciona imágenes",
            filetypes=[("Imágenes", " ".join("*" + extension for extension in FORMATOS_ENTRADA)), ("Todos los archivos", "*.*")],
        )
        actuales = set(self.archivos)
        for ruta in rutas:
            archivo = Path(ruta)
            if archivo not in actuales:
                self.archivos.append(archivo)
                self.lista.insert(tk.END, str(archivo))
                actuales.add(archivo)
        self.estado.set(f"{len(self.archivos)} imagen(es) en la lista.")

    def _quitar_seleccion(self) -> None:
        """Quita de la lista solo los elementos que estén seleccionados."""
        indices = list(self.lista.curselection())
        for indice in reversed(indices):
            self.lista.delete(indice)
            del self.archivos[indice]
        self.estado.set(f"{len(self.archivos)} imagen(es) en la lista.")

    def _vaciar_lista(self) -> None:
        """Limpia todos los archivos añadidos."""
        self.archivos.clear()
        self.lista.delete(0, tk.END)
        self.estado.set("La lista está vacía.")

    def _elegir_carpeta(self) -> None:
        """Recuerda la carpeta donde se guardarán todas las conversiones."""
        ruta = filedialog.askdirectory(title="Elige la carpeta de destino")
        if ruta:
            self.carpeta_salida.set(ruta)
            self.etiqueta_carpeta.configure(text=ruta)

    def _actualizar_calidad(self, _evento: object = None) -> None:
        """La calidad solo aplica al formato WebP; PNG se guarda sin pérdida."""
        habilitado = self.formato_salida.get() == "WEBP"
        estado = "normal" if habilitado else "disabled"
        self.control_calidad.configure(state=estado)
        self.etiqueta_calidad.configure(state=estado)

    def _mostrar_calidad(self, valor: str) -> None:
        """Muestra el número entero elegido junto al control deslizante."""
        numero = int(float(valor))
        self.calidad_webp.set(numero)
        self.etiqueta_calidad.configure(text=str(numero))

    def _mostrar_tamano(self, valor: str) -> None:
        """Actualiza la etiqueta del porcentaje de escala elegido."""
        porcentaje = int(float(valor))
        self.porcentaje_tamano.set(porcentaje)
        self.etiqueta_tamano.configure(text=f"{porcentaje} %")

    def _convertir(self) -> None:
        """Convierte y escala las imágenes; los originales quedan intactos."""
        if not self.archivos:
            messagebox.showinfo("Faltan imágenes", "Añade al menos una imagen a la lista.")
            return
        if not self.carpeta_salida.get():
            messagebox.showinfo("Falta la carpeta", "Elige dónde quieres guardar las imágenes convertidas.")
            return

        formato = self.formato_salida.get()
        extension = ".webp" if formato == "WEBP" else ".png"
        correctas = 0
        errores: list[str] = []

        # Crea también la carpeta si fue borrada después de abrir la aplicación.
        carpeta_destino = Path(self.carpeta_salida.get())
        carpeta_destino.mkdir(parents=True, exist_ok=True)
        escala = self.porcentaje_tamano.get() / 100

        for origen in self.archivos:
            try:
                # ImageOps corrige la orientación indicada por la cámara antes de guardar.
                with Image.open(origen) as imagen_original:
                    imagen = ImageOps.exif_transpose(imagen_original)
                    # Redimensiona de forma proporcional usando un filtro de alta calidad.
                    if escala != 1:
                        nuevo_ancho = max(1, round(imagen.width * escala))
                        nuevo_alto = max(1, round(imagen.height * escala))
                        imagen = imagen.resize((nuevo_ancho, nuevo_alto), Image.Resampling.LANCZOS)

                    if formato == "PNG":
                        # PNG admite transparencia; convertimos paletas y CMYK a RGB/RGBA.
                        modo = "RGBA" if "A" in imagen.getbands() else "RGB"
                        imagen = imagen.convert(modo)
                        opciones = {"format": "PNG", "optimize": True}
                    else:
                        # WebP admite transparencia, así que solo pasamos a RGB si no hay alfa.
                        modo = "RGBA" if "A" in imagen.getbands() else "RGB"
                        imagen = imagen.convert(modo)
                        opciones = {"format": "WEBP", "quality": self.calidad_webp.get(), "method": 6}

                    destino = carpeta_destino / f"{origen.stem}{extension}"
                    # Si ya existe un archivo con ese nombre, añade un número para conservarlo.
                    contador = 1
                    while destino.exists():
                        destino = carpeta_destino / f"{origen.stem}_{contador}{extension}"
                        contador += 1
                    imagen.save(destino, **opciones)
                    correctas += 1
            except (OSError, UnidentifiedImageError, ValueError) as error:
                errores.append(f"{origen.name}: {error}")

        resumen = f"Conversión terminada: {correctas} de {len(self.archivos)} imagen(es)."
        self.estado.set(resumen)
        if errores:
            detalle = "\n".join(errores[:8])
            if len(errores) > 8:
                detalle += f"\n… y {len(errores) - 8} error(es) más."
            messagebox.showwarning("Conversión completada con errores", f"{resumen}\n\n{detalle}")
        else:
            messagebox.showinfo("Listo", f"{resumen}\n\nArchivos guardados en:\n{self.carpeta_salida.get()}")


def main() -> None:
    """Punto de entrada; al abrir este archivo se muestra la ventana."""
    ventana = tk.Tk()
    ConvertidorImagenes(ventana)
    ventana.mainloop()


if __name__ == "__main__":
    main()




