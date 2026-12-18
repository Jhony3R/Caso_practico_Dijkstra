"""Ventana local del simulador. Requiere Python 3.10+ y Pillow 10.1+."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from PIL import Image, ImageTk

from dibujar_grafo import dibujar_comparacion
from simulacion_dijkstra import (
    ENLACES,
    ENLACE_VARIABLE,
    LATENCIA_COMPARACION_BE,
    ROUTERS,
    construir_red,
    dijkstra,
)


class Simulador(ttk.Frame):
    def __init__(self, ventana: tk.Tk):
        super().__init__(ventana, padding=16)
        self.pack(fill="both", expand=True)
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        controles = ttk.Frame(self, padding=(0, 0, 16, 0))
        controles.grid(row=0, column=0, sticky="nsw")
        ttk.Label(controles, text="Ruta a comparar", style="Titulo.TLabel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 10)
        )
        self.origen = tk.StringVar(value="A")
        self.destino = tk.StringVar(value="F")
        for fila, titulo, variable in (
            (1, "Origen", self.origen), (2, "Destino", self.destino)
        ):
            ttk.Label(controles, text=titulo).grid(row=fila, column=0, sticky="w")
            ttk.Combobox(controles, values=ROUTERS, textvariable=variable,
                         state="readonly", width=9).grid(row=fila, column=1, pady=3)

        ttk.Label(controles, text="Latencias editables (ms)", style="Titulo.TLabel").grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(17, 8)
        )
        self.latencias = {}
        for fila, (u, v, peso) in enumerate(ENLACES, start=4):
            valor = LATENCIA_COMPARACION_BE if (u, v) == ENLACE_VARIABLE else peso
            variable = tk.StringVar(value=str(valor))
            self.latencias[u, v] = variable
            ttk.Label(controles, text=f"{u}–{v}").grid(row=fila, column=0, sticky="w")
            ttk.Entry(controles, textvariable=variable, width=12).grid(row=fila, column=1, pady=3)

        ttk.Button(controles, text="Calcular rutas", command=self.calcular).grid(
            row=12, column=0, columnspan=2, sticky="ew", pady=(18, 6)
        )
        self.guardar = ttk.Button(controles, text="Guardar figura PNG", command=self.exportar)
        self.guardar.grid(row=13, column=0, columnspan=2, sticky="ew")
        self.estado = tk.StringVar()
        ttk.Label(controles, textvariable=self.estado, wraplength=175).grid(
            row=14, column=0, columnspan=2, sticky="w", pady=(10, 0)
        )

        resultados = ttk.Frame(self)
        resultados.grid(row=0, column=1, sticky="nsew")
        resultados.columnconfigure(0, weight=1)
        self.lienzo = tk.Canvas(resultados, width=780, height=385, bg="white", highlightthickness=0)
        self.lienzo.grid(row=0, column=0, sticky="ew")
        self.lienzo.bind("<Configure>", self.actualizar_vista)
        ttk.Label(resultados, text="Pasos de Dijkstra en el escenario editable",
                  style="Titulo.TLabel").grid(row=1, column=0, sticky="w", pady=(10, 5))
        columnas = ("router", "latencia", "actualizaciones")
        self.tabla = ttk.Treeview(resultados, columns=columnas, show="headings", height=6)
        for columna, titulo, ancho in zip(
            columnas, ("Router procesado", "Latencia (ms)", "Nuevas distancias desde el origen (ms)"),
            (145, 110, 390),
        ):
            self.tabla.heading(columna, text=titulo)
            self.tabla.column(columna, width=ancho)
        self.tabla.grid(row=2, column=0, sticky="ew")

        self.figura = None
        for variable in (self.origen, self.destino, *self.latencias.values()):
            variable.trace_add("write", self.marcar_pendiente)
        self.calcular()

    def marcar_pendiente(self, *_):
        self.estado.set("Pulsa «Calcular rutas» para actualizar la figura.")
        self.guardar.state(["disabled"])

    def calcular(self):
        cambios = {}
        for (u, v), variable in self.latencias.items():
            try:
                peso = int(variable.get())
                if not 0 <= peso <= 9999:
                    raise ValueError
            except ValueError:
                self.estado.set(f"Ingresa un entero entre 0 y 9999 para {u}–{v}.")
                return
            cambios[u, v] = peso

        origen, destino = self.origen.get(), self.destino.get()
        inicial = construir_red()
        editada = construir_red(cambios=cambios)
        pasos = []
        resultado_inicial = dijkstra(inicial, origen, destino)
        resultado_editado = dijkstra(editada, origen, destino, pasos=pasos)
        self.figura = dibujar_comparacion(
            origen, destino, inicial, resultado_inicial, editada, resultado_editado
        )
        for fila in self.tabla.get_children():
            self.tabla.delete(fila)
        for router, latencia, mejoras in pasos:
            actualizaciones = ", ".join(f"{nodo} = {peso}" for nodo, peso in mejoras.items())
            self.tabla.insert("", "end", values=(router, latencia, actualizaciones or "—"))
        self.actualizar_vista()
        self.guardar.state(["!disabled"])
        self.estado.set("Figura lista para guardar.")

    def actualizar_vista(self, _evento=None):
        if self.figura is None:
            return
        ancho = max(self.lienzo.winfo_width(), 1)
        alto = max(self.lienzo.winfo_height(), 1)
        vista = self.figura.copy()
        vista.thumbnail((ancho, alto), Image.Resampling.LANCZOS)
        self.vista = ImageTk.PhotoImage(vista, master=self.lienzo)
        self.lienzo.delete("all")
        self.lienzo.create_image(ancho // 2, alto // 2, image=self.vista)

    def exportar(self):
        ruta = filedialog.asksaveasfilename(
            parent=self, defaultextension=".png", filetypes=[("Imagen PNG", "*.png")],
            initialfile="resultado_dijkstra.png",
        )
        if ruta:
            try:
                self.figura.save(ruta, format="PNG", dpi=(300, 300))
            except OSError as error:
                messagebox.showerror("No se pudo guardar la figura", str(error), parent=self)
                return
            self.estado.set("Figura PNG guardada.")


def main():
    ventana = tk.Tk()
    ventana.title("Simulador de rutas con Dijkstra")
    ventana.minsize(990, 640)
    ttk.Style(ventana).configure("Titulo.TLabel", font=("Segoe UI", 11, "bold"))
    Simulador(ventana)
    ventana.mainloop()


if __name__ == "__main__":
    main()
