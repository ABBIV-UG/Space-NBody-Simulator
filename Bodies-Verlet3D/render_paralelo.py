"""
Render paralelo de N cuerpos en 3D con Manim Community (cámara fija).

Uso desde Jupyter (este archivo en la misma carpeta que el notebook):

    from render_paralelo import renderizar
    video = renderizar(calidad="-ql", ARCHIVO_CSV="Cuerpos_3D.csv")

CSV: t, x1, y1, z1, x2, y2, z2, ...   (con o sin encabezado)

Cómo funciona: cada fotograma depende solo de su índice, así que los fotogramas
se reparten en tramos iguales. Cada tramo lo dibuja un proceso independiente de
Python y al final los videos se unen sin recodificar.
"""
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path

import numpy as np

# ======================= PARÁMETROS POR DEFECTO =======================
# Se pueden cambiar desde la celda: renderizar(PHI_GRADOS=40, ...)
PARAMETROS = dict(
    ARCHIVO_CSV="Cuerpos_3D.csv",
    # Filas y velocidad
    FILA_INICIO=0,              # primera fila de datos que se anima
    FILAS_A_ANIMAR=None,        # cuántas filas (None = hasta el final)
    FILAS_POR_SEGUNDO=None,     # velocidad (None = ajustar a DURACION_AUTO)
    DURACION_AUTO=25,           # segundos; solo si FILAS_POR_SEGUNDO es None
    PAUSA_FINAL=0.5,            # segundos con la imagen final quieta
    # Cámara (fija)
    PHI_GRADOS=68,              # 0 = desde arriba, 90 = de lado
    THETA_GRADOS=-52,           # giro alrededor del eje z
    PERSPECTIVA=6.0,            # menor = más perspectiva (mínimo 2)
    MARGEN=0.12,                # fracción de pantalla libre en cada borde
    MOSTRAR_EJES=True,
    # Estela
    ESTELA_S=0.75,               # segundos de video que tarda en desaparecer
    ESTELA_CAIDA=1.8,           # >1 se apaga antes; 1 = lineal
    ESTELA_ANCHO=(0.4, 3.2),    # grosor (cola, cabeza)
    ESTELA_SEGMENTOS=48,        # más = degradado más suave, más lento
    ESTELA_BRILLO=True,
    # Estética
    FONDO="#05060a",
    COLORES=["#ff3d5a", "#3dff9a", "#3db4ff", "#ffd23d", "#ff8a3d", "#c13dff"],
    RADIO_CUERPO=0.075,
    CAPAS_HALO=0,
    HALO_RADIO=0.005,
    HALO_INTENSIDAD=0.05,
    PROFUNDIDAD_TAMANO=1.5,     # los cercanos se ven más grandes (0 = sin efecto)
    ESTRELLAS=90,
    MOSTRAR_TIEMPO=True,
)

# Mismas opciones que la línea de comandos de Manim
CALIDADES = {
    "-ql": ("low_quality", "480p15"),
    "-qm": ("medium_quality", "720p30"),
    "-qh": ("high_quality", "1080p60"),
    "-qp": ("production_quality", "1440p60"),
    "-qk": ("fourk_quality", "2160p60"),
}
CRF = "18"                      # calidad H.264: menor = mejor y archivo más grande
PRESET = "veryfast"             # "medium" = archivo más pequeño, pero más lento
# ======================================================================


# ----------------------------------------------------------------------
#  Parte 1: dibujo (solo se ejecuta dentro de los procesos trabajadores)
# ----------------------------------------------------------------------
def cargar_csv(p):
    ruta = p["ARCHIVO_CSV"]
    with open(ruta, encoding="utf-8-sig") as f:
        primera = f.readline().split(",")
    try:
        [float(c) for c in primera]
        saltar = 0
    except ValueError:
        saltar = 1                                  # había encabezado
    d = np.loadtxt(ruta, delimiter=",", skiprows=saltar, ndmin=2,
                   encoding="utf-8-sig")
    if d.shape[1] < 4 or (d.shape[1] - 1) % 3:
        raise ValueError("El CSV debe tener t y luego x,y,z por cada cuerpo.")
    inicio = p["FILA_INICIO"]
    fin = None if p["FILAS_A_ANIMAR"] is None else inicio + p["FILAS_A_ANIMAR"]
    d = d[inicio:fin]
    if len(d) < 2:
        raise ValueError("Se necesitan al menos 2 filas; revisa FILA_INICIO y FILAS_A_ANIMAR.")
    if not np.isfinite(d).all():
        raise ValueError("Hay valores nan/inf en el CSV (¿colisión o paso h muy grande?).")
    return d[:, 0], d[:, 1:].reshape(len(d), -1, 3)


class Animacion:
    """Dibuja cualquier fotograma de la animación a partir de su número."""

    def __init__(self, p, calidad, carpeta_media):
        import manim as mn
        from manim.camera.camera import Camera

        mn.config.verbosity = "WARNING"
        mn.config.quality = CALIDADES[calidad][0]
        mn.config.media_dir = str(carpeta_media)    # propia de cada proceso
        mn.config.background_color = p["FONDO"]

        self.mn, self.p = mn, p
        self.fps = int(round(mn.config.frame_rate))
        self.ancho, self.alto = mn.config.pixel_width, mn.config.pixel_height
        self.camara = Camera()
        self._preparar_datos()
        self._crear_objetos()

    # -------------------- datos y proyección --------------------
    def _matriz_camara(self):
        a = -np.radians(self.p["THETA_GRADOS"]) - np.pi / 2
        b = -np.radians(self.p["PHI_GRADOS"])
        rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
        rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
        return rx @ rz

    def _preparar_datos(self):
        p, config = self.p, self.mn.config
        t, pos = cargar_csv(p)
        filas, n = len(t), pos.shape[1]

        if p["FILAS_POR_SEGUNDO"] is None:
            duracion = p["DURACION_AUTO"]
        else:
            duracion = (filas - 1) / p["FILAS_POR_SEGUNDO"]
        N = max(2, int(round(duracion * self.fps)) + 1)

        centro = (pos.min(axis=(0, 1)) + pos.max(axis=(0, 1))) / 2
        rel = pos - centro
        radio = np.linalg.norm(rel, axis=2).max() or 1.0
        rot = self._matriz_camara()
        foco = max(p["PERSPECTIVA"], 2.0) * radio

        def proyectar(v):
            q = v @ rot.T
            factor = foco / (foco - q[..., 2])
            return q[..., :2] * factor[..., None], q[..., 2], factor

        xy, _, _ = proyectar(rel)
        minimo, maximo = xy.min(axis=(0, 1)), xy.max(axis=(0, 1))
        medio = (minimo + maximo) / 2
        medidas = np.array([config.frame_width, config.frame_height]) * (1 - 2 * p["MARGEN"])
        escala = np.min(medidas / np.maximum(maximo - minimo, 1e-12))

        S = int(np.clip(np.ceil((filas - 1) / (N - 1)), 1, 10))
        M = (N - 1) * S + 1
        fila = np.linspace(0, filas - 1, M)
        base = np.arange(filas)
        planos = rel.reshape(filas, -1)
        cuadros = np.stack([np.interp(fila, base, c) for c in planos.T], axis=1)

        q, self.prof, self.fac = proyectar(cuadros.reshape(M, n, 3))
        q = (q - medio) * escala
        self.pantalla = np.concatenate([q, np.zeros(q.shape[:-1] + (1,))], axis=-1)
        self.tk = np.interp(fila, base, t)
        self.S, self.N, self.n = S, N, n
        self.filas, self.duracion = filas, duracion
        self.total = (N - 1) + max(1, int(round(p["PAUSA_FINAL"] * self.fps)))

    # -------------------- objetos gráficos --------------------
    def _cuerpo(self, color):
        mn, p = self.mn, self.p
        r, capas_halo = p["RADIO_CUERPO"], p["CAPAS_HALO"]
        capas = []
        if capas_halo > 0:
            op = 1 - (1 - p["HALO_INTENSIDAD"]) ** (1 / capas_halo)
            for k in range(capas_halo, 0, -1):
                radio = r * (1 + (p["HALO_RADIO"] - 1) * (k / capas_halo) ** 1.5)
                capas.append(mn.Dot(radius=radio, color=color, fill_opacity=op, stroke_width=0))
        nucleo = mn.Dot(radius=r, color=color, stroke_width=0)
        centro = mn.Dot(radius=r * 0.45,
                        color=mn.interpolate_color(mn.ManimColor(color), mn.WHITE, 0.75),
                        stroke_width=0)
        return mn.VGroup(*capas, nucleo, centro)

    def _estela(self, color, ancho_extra=1.0, opacidad=1.0):
        mn, p = self.mn, self.p
        total = p["ESTELA_SEGMENTOS"]
        w0, w1 = p["ESTELA_ANCHO"]
        segmentos = []
        for j in range(total):
            fr = (j + 1) / total
            segmentos.append(mn.VMobject(
                stroke_color=color, stroke_width=(w0 + (w1 - w0) * fr) * ancho_extra,
                stroke_opacity=0.95 * fr ** p["ESTELA_CAIDA"] * opacidad,
                cap_style=mn.CapStyleType.BUTT))
        return mn.VGroup(*segmentos)

    def _texto_tiempo(self, texto):
        mn = self.mn
        return (mn.Text(texto, font_size=22, color="#9aa4b2")
                .to_corner(mn.UL, buff=0.35).set_z_index(100))

    def _crear_objetos(self):
        mn, p, config = self.mn, self.p, self.mn.config

        # Fondo fijo (estrellas y ejes): se dibuja UNA vez y se reutiliza
        fijos = []
        if p["ESTRELLAS"]:
            rng = np.random.default_rng(7)
            w, h = config.frame_width / 2, config.frame_height / 2
            fijos.append(mn.VGroup(*[
                mn.Dot([rng.uniform(-w, w), rng.uniform(-h, h), 0],
                       radius=rng.uniform(0.006, 0.02), color=mn.WHITE,
                       fill_opacity=rng.uniform(0.12, 0.55), stroke_width=0)
                for _ in range(p["ESTRELLAS"])]).set_z_index(-10))
        if p["MOSTRAR_EJES"]:
            origen = np.array([-config.frame_width / 2 + 0.9,
                               -config.frame_height / 2 + 0.9, 0])
            for eje, nombre in zip(np.eye(3), "xyz"):
                d = self._matriz_camara() @ eje
                punta = origen + 0.55 * np.array([d[0], d[1], 0])
                fijos.append(mn.Line(origen, punta, color="#7b8494", stroke_width=2))
                fijos.append(mn.Text(nombre, font_size=18, color="#9aa4b2")
                             .move_to(origen + 1.3 * (punta - origen)))
        self.camara.reset()
        self.camara.capture_mobjects(fijos)
        self.fondo = self.camara.pixel_array.copy()

        colores = [p["COLORES"][k % len(p["COLORES"])] for k in range(self.n)]
        self.halos = ([self._estela(c, 3.2, 0.22) for c in colores]
                      if p["ESTELA_BRILLO"] else [])
        self.estelas = [self._estela(c) for c in colores]
        self.cuerpos = [self._cuerpo(c) for c in colores]
        self.ancho_base = self.cuerpos[0].width
        self.largo = max(1, int(p["ESTELA_S"] * self.fps * self.S))
        self.texto, self.etiqueta = None, None

    # -------------------- un fotograma --------------------
    def indice(self, cuadro):
        """Posición en los datos que corresponde al fotograma número `cuadro`."""
        return min(cuadro, self.N - 1) * self.S

    def dibujar(self, cuadro):
        i = self.indice(cuadro)
        segmentos = self.p["ESTELA_SEGMENTOS"]
        bordes = np.linspace(i - self.largo, i, segmentos + 1)
        bordes = np.clip(np.round(bordes).astype(int), 0, None)

        for k in range(self.n):
            grupos = [self.estelas[k]] + ([self.halos[k]] if self.halos else [])
            for j in range(segmentos):
                a, b = bordes[j], bordes[j + 1]
                for grupo in grupos:
                    if b > a:
                        grupo[j].set_points_as_corners(self.pantalla[a:b + 1, k])
                    else:
                        grupo[j].clear_points()

        for orden, k in enumerate(np.argsort(self.prof[i])):        # lejos -> cerca
            g = self.cuerpos[k]
            g.set_width(self.ancho_base * self.fac[i, k] ** self.p["PROFUNDIDAD_TAMANO"])
            g.move_to(self.pantalla[i, k])
            g.set_z_index(20 + int(orden))

        objetos = [*self.halos, *self.estelas, *self.cuerpos]
        if self.p["MOSTRAR_TIEMPO"]:
            texto = f"t = {self.tk[i]:.1f}"
            if texto != self.texto:
                self.texto, self.etiqueta = texto, self._texto_tiempo(texto)
            objetos.append(self.etiqueta)

        self.camara.set_pixel_array(self.fondo)
        self.camara.capture_mobjects(objetos)
        return self.camara.pixel_array


class Codificador:
    """Escribe fotogramas RGBA en un MP4 H.264 usando PyAV (viene con Manim)."""

    def __init__(self, ruta, ancho, alto, fps):
        import av
        self.av = av
        self.contenedor = av.open(str(ruta), mode="w")
        self.flujo = self.contenedor.add_stream("libx264", rate=fps)
        self.flujo.width, self.flujo.height = ancho, alto
        self.flujo.pix_fmt = "yuv420p"
        # bf=0 (sin fotogramas B) permite unir los tramos sin problemas de tiempos
        self.flujo.options = {"crf": CRF, "preset": PRESET, "bf": "0", "threads": "1"}

    def escribir(self, pixeles):
        cuadro = self.av.VideoFrame.from_ndarray(np.ascontiguousarray(pixeles), format="rgba")
        for paquete in self.flujo.encode(cuadro):
            self.contenedor.mux(paquete)

    def cerrar(self):
        for paquete in self.flujo.encode():
            self.contenedor.mux(paquete)
        self.contenedor.close()


def _trabajador(ruta_tarea):
    tarea = json.loads(Path(ruta_tarea).read_text(encoding="utf-8"))
    if os.name != "nt" and tarea["prioridad_baja"]:
        os.nice(10)                      # en Windows la prioridad la fija el padre
    carpeta = Path(tarea["carpeta"])
    t0 = time.perf_counter()
    anim = Animacion(tarea["parametros"], tarea["calidad"], carpeta / tarea["media"])

    if tarea["modo"] == "calibrar":
        cod = Codificador(carpeta / "calibracion.mp4", anim.ancho, anim.alto, anim.fps)
        cod.escribir(anim.dibujar(0))                    # calentamiento
        preparacion = time.perf_counter() - t0
        muestras = np.linspace(0, anim.N - 1, tarea["muestras"]).astype(int)
        inicio = time.perf_counter()
        for c in muestras:
            cod.escribir(anim.dibujar(int(c)))
        cod.cerrar()
        por_cuadro = (time.perf_counter() - inicio) / len(muestras)
        import manim
        (carpeta / "calibracion.json").write_text(json.dumps(dict(
            por_cuadro=por_cuadro, preparacion=preparacion,
            total=anim.total, fps=anim.fps, ancho=anim.ancho, alto=anim.alto,
            filas=anim.filas, cuerpos=anim.n, duracion=anim.duracion,
            version_manim=manim.__version__)), encoding="utf-8")
        return

    a, b, k = tarea["desde"], tarea["hasta"], tarea["numero"]
    cod = Codificador(carpeta / f"parte_{k:03d}.mp4", anim.ancho, anim.alto, anim.fps)
    ultimo_i, pixeles, aviso = None, None, 0.0
    with open(carpeta / f"progreso_{k:03d}.txt", "a", encoding="utf-8") as progreso:
        progreso.write("0\n")
        progreso.flush()
        for hechos, cuadro in enumerate(range(a, b), start=1):
            i = anim.indice(cuadro)
            if i != ultimo_i:            # la pausa final reutiliza la imagen
                pixeles, ultimo_i = anim.dibujar(cuadro), i
            cod.escribir(pixeles)
            if time.perf_counter() - aviso > 0.5 or cuadro == b - 1:
                progreso.write(f"{hechos}\n")
                progreso.flush()
                aviso = time.perf_counter()
    cod.cerrar()


# ----------------------------------------------------------------------
#  Parte 2: coordinador (se ejecuta en tu notebook)
# ----------------------------------------------------------------------
def _hms(segundos):
    s = int(round(max(0, segundos)))
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    return f"{h} h {m:02d} min" if h else f"{m} min {s:02d} s" if m else f"{s} s"


class Panel:
    """Mensajes en vivo. En Jupyter se redibuja en el mismo lugar."""

    def __init__(self):
        self.historial, self.encabezado = [], []
        try:
            from IPython import get_ipython
            from IPython.display import clear_output
            self.limpiar = clear_output if get_ipython() is not None else None
        except ImportError:
            self.limpiar = None
        self.ultimo_plano = 0.0

    def mensaje(self, texto):
        linea = f"[{datetime.now():%H:%M:%S}] {texto}"
        self.historial.append(linea)
        self.mostrar() if self.limpiar else print(linea, flush=True)

    def mostrar(self, vivo=()):
        if self.limpiar:
            self.limpiar(wait=True)
            print("\n".join([*self.encabezado, *self.historial, *vivo]), flush=True)
        elif vivo and time.time() - self.ultimo_plano > 10:
            print("\n".join(vivo), flush=True)
            self.ultimo_plano = time.time()


def _uso_equipo():
    try:
        import psutil
    except ImportError:
        return "CPU/RAM: instala psutil para verlas (%pip install psutil)"
    m = psutil.virtual_memory()
    return (f"CPU total: {psutil.cpu_percent():.0f} %   |   RAM: {m.percent:.0f} % "
            f"({m.available / 1e9:.1f} GB libres)")


def _lanzar(tarea, carpeta, nombre, prioridad_baja):
    ruta = carpeta / f"tarea_{nombre}.json"
    ruta.write_text(json.dumps(tarea), encoding="utf-8")
    entorno = dict(os.environ, PYTHONUTF8="1", OMP_NUM_THREADS="1",
                   OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    opciones = {}
    if os.name == "nt":
        opciones["creationflags"] = subprocess.CREATE_NO_WINDOW
        if prioridad_baja:
            opciones["creationflags"] |= subprocess.BELOW_NORMAL_PRIORITY_CLASS
    with open(carpeta / f"registro_{nombre}.txt", "w", encoding="utf-8") as registro:
        return subprocess.Popen(
            [sys.executable, str(Path(__file__).resolve()), str(ruta)],
            stdout=registro, stderr=subprocess.STDOUT, env=entorno, **opciones)


def _detener(procesos):
    for pr in procesos:
        if pr.poll() is None:
            pr.terminate()
    for pr in procesos:
        try:
            pr.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pr.kill()
            pr.wait()


def _error(carpeta, nombre, codigo):
    ruta = carpeta / f"registro_{nombre}.txt"
    cola = ruta.read_text(encoding="utf-8", errors="replace").strip().splitlines()[-25:]
    return RuntimeError(
        f"Falló el proceso '{nombre}' (código {codigo}).\n" + "\n".join(cola)
        + f"\n\nRegistro completo: {ruta}")


def _leer_progreso(ruta):
    try:
        lineas = ruta.read_text(encoding="utf-8").split("\n")
        return int(lineas[-2]) if len(lineas) > 1 else None   # última línea completa
    except (OSError, ValueError):
        return None


def _unir(partes, destino):
    """Une los tramos copiando los datos comprimidos (sin recodificar)."""
    import av
    lista = partes[0].parent / "lista.txt"
    lista.write_text("".join(f"file '{p.name}'\n" for p in partes), encoding="utf-8")
    cuadros = 0
    with av.open(str(lista), format="concat", options={"safe": "0"}) as entrada, \
            av.open(str(destino), mode="w") as salida:
        origen = entrada.streams.video[0]
        if hasattr(salida, "add_stream_from_template"):        # PyAV >= 14
            flujo = salida.add_stream_from_template(origen)
        else:
            flujo = salida.add_stream(template=origen)
        for paquete in entrada.demux(origen):
            if paquete.dts is None:
                continue
            paquete.stream = flujo
            salida.mux(paquete)
            cuadros += 1
    return cuadros


def renderizar(calidad="-qm", n_procesos=None, prioridad_baja=True,
               carpeta_salida="videos", nombre="Cuerpos3D",
               conservar_temporales=False, solo_estimar=False, **ajustes):
    """
    Renderiza en paralelo y devuelve la ruta del video.

    calidad        "-ql", "-qm", "-qh", "-qp" o "-qk" (igual que en Manim)
    n_procesos     None = automático (deja capacidad libre en el equipo)
    prioridad_baja Windows atiende primero a tus otros programas
    solo_estimar   True = solo calcula cuánto tardaría
    **ajustes      cualquier clave de PARAMETROS (PHI_GRADOS=40, ...)
    """
    calidad = "-q" + str(calidad).lstrip("-").removeprefix("q")
    if calidad not in CALIDADES:
        raise ValueError(f"Calidad no válida. Opciones: {', '.join(CALIDADES)}")
    desconocidos = set(ajustes) - set(PARAMETROS)
    if desconocidos:
        raise ValueError(f"Parámetros desconocidos: {', '.join(sorted(desconocidos))}")
    p = {**PARAMETROS, **ajustes}

    csv = Path(p["ARCHIVO_CSV"]).expanduser()
    if not csv.is_file():
        csv = Path(__file__).resolve().parent / p["ARCHIVO_CSV"]
    if not csv.is_file():
        raise FileNotFoundError(f"No encuentro el CSV: {p['ARCHIVO_CSV']} "
                                f"(carpeta actual: {Path.cwd()})")
    p["ARCHIVO_CSV"] = str(csv.resolve())

    hilos = os.cpu_count() or 4
    automatico = max(1, min(6, hilos // 2 - 1))
    if calidad == "-qk":                    # cada proceso en 4K usa ~1.5 GB de RAM
        automatico = min(3, automatico)
    n_procesos = automatico if n_procesos is None else int(n_procesos)
    if n_procesos < 1:
        raise ValueError("n_procesos debe ser 1 o más.")

    salida = Path(carpeta_salida).resolve()
    salida.mkdir(parents=True, exist_ok=True)
    carpeta = salida / f"_temporal_{datetime.now():%Y%m%d_%H%M%S_%f}"
    carpeta.mkdir()

    panel = Panel()
    inicio_total = time.time()
    procesos, exito = [], False
    base = dict(parametros=p, calidad=calidad, carpeta=str(carpeta),
                prioridad_baja=prioridad_baja)
    try:
        _uso_equipo()                       # primera lectura de CPU (siempre 0)
        panel.mensaje("Paso 1/3: calibrando (leo el CSV y dibujo fotogramas de prueba)...")
        t0 = time.time()
        muestras = 12
        prueba = _lanzar(dict(base, modo="calibrar", media="media_cal", muestras=muestras),
                         carpeta, "calibracion", prioridad_baja)
        procesos = [prueba]
        while prueba.poll() is None:
            time.sleep(0.5)
            panel.mostrar([f"    calibrando... {_hms(time.time() - t0)}"])
        if prueba.returncode:
            raise _error(carpeta, "calibracion", prueba.returncode)
        cal = json.loads((carpeta / "calibracion.json").read_text(encoding="utf-8"))
        t_cal = time.time() - t0

        total = cal["total"]
        n = min(n_procesos, total)
        cortes = [round(k * total / n) for k in range(n + 1)]
        arranque = max(1.0, t_cal - muestras * cal["por_cuadro"])
        ideal = total / n * cal["por_cuadro"]
        minimo = arranque + ideal * 1.1
        maximo = arranque * 1.5 + ideal * (2.0 if n > 1 else 1.4)

        panel.encabezado = [
            "=" * 66,
            f" Manim {cal['version_manim']}  |  {calidad}  {cal['ancho']}x{cal['alto']} "
            f"a {cal['fps']} fps",
            f" Datos: {cal['filas']} filas, {cal['cuerpos']} cuerpos  ({csv.name})",
            f" Video: {total / cal['fps']:.1f} s = {total} fotogramas",
            f" Procesos: {n} de {hilos} hilos lógicos  |  prioridad "
            f"{'baja' if prioridad_baja else 'normal'}",
            f" Prueba: {cal['por_cuadro'] * 1000:.0f} ms por fotograma en un proceso",
            f" ESTIMADO INICIAL: entre {_hms(minimo)} y {_hms(maximo)}",
            f" (en un solo proceso serían unos {_hms(arranque + total * cal['por_cuadro'])})",
            "=" * 66,
        ]
        if not panel.limpiar:
            print("\n".join(panel.encabezado), flush=True)
        panel.mensaje(f"Calibración lista en {_hms(t_cal)}.")
        if solo_estimar:
            exito = True
            panel.mensaje("solo_estimar=True: no se renderiza.")
            return None

        panel.mensaje(f"Paso 2/3: lanzando {n} procesos (~{total // n} fotogramas cada uno).")
        procesos = [
            _lanzar(dict(base, modo="render", media=f"media_{k:03d}",
                         numero=k, desde=cortes[k], hasta=cortes[k + 1]),
                    carpeta, f"{k:03d}", prioridad_baja)
            for k in range(n)]

        t_render = time.time()
        comienzo, terminados = {}, set()
        while len(terminados) < n:
            time.sleep(1.0)
            ahora = time.time()
            filas, hechos_total, restantes, velocidad = [], 0, [], 0.0
            for k, pr in enumerate(procesos):
                a, b = cortes[k], cortes[k + 1]
                codigo = pr.poll()
                if codigo not in (None, 0):
                    raise _error(carpeta, f"{k:03d}", codigo)
                leido = _leer_progreso(carpeta / f"progreso_{k:03d}.txt")
                if leido is not None:
                    comienzo.setdefault(k, (ahora, leido))
                hechos = b - a if codigo == 0 else (leido or 0)
                hechos_total += hechos

                if codigo == 0:
                    estado = "terminado"
                    if k not in terminados:
                        terminados.add(k)
                        panel.mensaje(f"Proceso {k + 1}/{n} terminó su tramo "
                                      f"({_hms(ahora - t_render)}).")
                elif leido is None:
                    estado = "arrancando (cargando Manim y datos)"
                    restantes.append(None)
                else:
                    t_ini, c_ini = comienzo[k]
                    fps = (hechos - c_ini) / (ahora - t_ini) if ahora - t_ini > 3 else 0
                    velocidad += fps
                    restantes.append((b - a - hechos) / fps if fps > 0 else None)
                    estado = ("cerrando archivo" if hechos == b - a
                              else f"dibujando {fps:5.1f} fps" if fps else "dibujando")
                lleno = int(20 * hechos / (b - a))
                filas.append(f"  P{k + 1:<2} [{'#' * lleno}{'.' * (20 - lleno)}] "
                             f"{hechos:>5}/{b - a:<5} cuadros {a}-{b - 1}  {estado}")

            transcurrido = ahora - t_render
            if restantes and all(r is not None for r in restantes):
                falta = f"{_hms(max(restantes))}"
                hora = datetime.fromtimestamp(ahora + max(restantes))
                falta += f"  (termina ~{hora:%H:%M:%S})"
            else:
                falta = "calculando..." if restantes else "0 s"
            panel.mostrar([
                "",
                f"TOTAL {100 * hechos_total / total:5.1f} %  "
                f"({hechos_total}/{total} fotogramas)",
                f"Transcurrido: {_hms(transcurrido)}   |   Falta: {falta}",
                f"Velocidad conjunta: {velocidad:.1f} fotogramas/s   |   {_uso_equipo()}",
                *filas,
                "(para cancelar usa el botón de interrumpir la celda)",
            ])

        panel.mensaje("Paso 3/3: uniendo los tramos...")
        partes = [carpeta / f"parte_{k:03d}.mp4" for k in range(n)]
        unido = carpeta / "unido.mp4"
        cuadros = _unir(partes, unido)
        if cuadros != total:
            raise RuntimeError(f"El video unido tiene {cuadros} fotogramas y deberían "
                               f"ser {total}. Revisa {carpeta}")

        final = salida / f"{nombre}_{CALIDADES[calidad][1]}.mp4"
        try:
            os.replace(unido, final)
        except PermissionError:             # el video anterior sigue abierto
            final = salida / f"{final.stem}_{datetime.now():%H%M%S}.mp4"
            os.replace(unido, final)
        exito = True
        panel.mensaje(f"LISTO en {_hms(time.time() - inicio_total)}. "
                      f"{cuadros} fotogramas, {final.stat().st_size / 1e6:.1f} MB")
        panel.mensaje(f"Video: {final}")
        return final

    except KeyboardInterrupt:
        panel.mensaje("Cancelado por el usuario. Cerrando procesos...")
        raise
    finally:
        _detener(procesos)
        if exito and not conservar_temporales:
            shutil.rmtree(carpeta, ignore_errors=True)
        elif not exito:
            print(f"Archivos temporales y registros en: {carpeta}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Este archivo se usa desde Jupyter: from render_paralelo import renderizar")
    try:
        _trabajador(sys.argv[1])
    except Exception:
        traceback.print_exc()
        sys.exit(1)
