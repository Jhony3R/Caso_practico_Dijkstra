"""Genera la figura de los dos escenarios con los datos del simulador."""

from PIL import Image, ImageDraw, ImageFont

from simulacion_dijkstra import ENLACES


TINTA = "#172B3A"
SECUNDARIO = "#4E6573"
CLARO = "#E1E9ED"
PANEL = "#F7FAFB"
ENLACE = "#738793"
RUTA = "#006C67"
RUTA_FONDO = "#E0F2EF"
CAMBIO = "#A33D16"
CAMBIO_FONDO = "#FBEDE4"


def fuente(tamano, negrita=False):
    nombre = "segoeuib.ttf" if negrita else "segoeui.ttf"
    try:
        return ImageFont.truetype(nombre, tamano)
    except OSError:
        return ImageFont.load_default(size=tamano)


def dibujar_panel(dibujo, izquierda, titulo, red, resultado, cambios):
    superior = 180
    ancho = 832
    dibujo.rounded_rectangle(
        (izquierda, superior, izquierda + ancho, 745),
        radius=24,
        fill=PANEL,
        outline=CLARO,
        width=2,
    )
    dibujo.text((izquierda + 34, superior + 25), titulo, fill=TINTA, font=fuente(33, True))
    dibujo.text(
        (izquierda + 34, superior + 71),
        "Pesos modificados en naranja" if cambios else "Pesos de la red original",
        fill=CAMBIO if cambios else SECUNDARIO,
        font=fuente(25),
    )

    ruta, latencia = resultado if resultado is not None else ([], None)
    enlaces_ruta = {frozenset((u, v)) for u, v in zip(ruta, ruta[1:])}
    puntos = {
        "A": (izquierda + 84, 465),
        "B": (izquierda + 275, 338),
        "C": (izquierda + 275, 592),
        "D": (izquierda + 557, 592),
        "E": (izquierda + 557, 338),
        "F": (izquierda + 748, 465),
    }
    desplazamientos = {
        ("A", "B"): (-16, -23),
        ("A", "C"): (-16, 23),
        ("B", "C"): (-34, 0),
        ("B", "E"): (0, -29),
        ("C", "D"): (0, 30),
        ("D", "E"): (34, 0),
        ("D", "F"): (16, 23),
        ("E", "F"): (16, -23),
    }

    for u, v, _ in ENLACES:
        en_ruta = frozenset((u, v)) in enlaces_ruta
        dibujo.line((*puntos[u], *puntos[v]), fill=RUTA if en_ruta else ENLACE, width=10 if en_ruta else 4)

    for u, v, _ in ENLACES:
        en_ruta = frozenset((u, v)) in enlaces_ruta
        cambio = (u, v) in cambios
        x, y = puntos[u]
        xx, yy = puntos[v]
        dx, dy = desplazamientos[(u, v)]
        centro = ((x + xx) // 2 + dx, (y + yy) // 2 + dy)
        etiqueta = str(red[u][v])
        letra = fuente(27, en_ruta or cambio)
        izq, arriba, der, abajo = dibujo.textbbox(centro, etiqueta, font=letra, anchor="mm")
        fondo = CAMBIO_FONDO if cambio else RUTA_FONDO if en_ruta else PANEL
        color = CAMBIO if cambio else RUTA if en_ruta else TINTA
        dibujo.rounded_rectangle((izq - 9, arriba - 4, der + 9, abajo + 4), radius=10, fill=fondo)
        dibujo.text(centro, etiqueta, font=letra, anchor="mm", fill=color)

    for nodo, (x, y) in puntos.items():
        color = RUTA if nodo in ruta else ENLACE
        dibujo.ellipse((x - 31, y - 31, x + 31, y + 31), fill="white", outline=color, width=5)
        dibujo.text((x, y), nodo, anchor="mm", fill=TINTA, font=fuente(32, True))

    dibujo.line((izquierda + 34, 658, izquierda + ancho - 34, 658), fill=CLARO, width=2)
    dibujo.text((izquierda + 34, 682), " → ".join(ruta) or "Sin ruta", fill=RUTA, font=fuente(33, True))
    if latencia is not None:
        dibujo.text((izquierda + ancho - 34, 682), f"{latencia} ms", anchor="rt", fill=RUTA, font=fuente(33, True))


def dibujar_comparacion(origen, destino, red_inicial, resultado_inicial, red_editada, resultado_editado):
    figura = Image.new("RGB", (1800, 880), "white")
    dibujo = ImageDraw.Draw(figura)
    dibujo.text((52, 48), "Ruta de menor latencia con Dijkstra", fill=TINTA, font=fuente(54, True))
    dibujo.text(
        (52, 116),
        f"Red hipotética de seis routers · Origen {origen} · Destino {destino} · Enlaces bidireccionales",
        fill=SECUNDARIO,
        font=fuente(28),
    )
    cambios = {(u, v) for u, v, _ in ENLACES if red_editada[u][v] != red_inicial[u][v]}
    dibujar_panel(dibujo, 52, "Escenario inicial", red_inicial, resultado_inicial, set())
    dibujar_panel(dibujo, 916, "Escenario editable", red_editada, resultado_editado, cambios)
    dibujo.line((55, 795, 113, 795), fill=RUTA, width=10)
    dibujo.text((128, 795), "Ruta elegida", anchor="lm", fill=TINTA, font=fuente(25))
    dibujo.line((340, 795, 398, 795), fill=ENLACE, width=4)
    dibujo.text((413, 795), "Otros enlaces", anchor="lm", fill=TINTA, font=fuente(25))
    dibujo.text((661, 795), "Los números de los enlaces están en milisegundos (ms).", anchor="lm", fill=SECUNDARIO, font=fuente(25))
    return figura
