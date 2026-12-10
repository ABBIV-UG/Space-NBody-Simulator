"""
Render paralelo de N cuerpos en 2D con Manim Community (cámara móvil o fija).

Uso desde Jupyter (este archivo en la misma carpeta que el notebook):

    from render_paralelo_2d import renderizar
    video = renderizar(calidad="-ql", ARCHIVO_CSV="Galaxia.csv")

CSV: t, x1, y1, x2, y2, ...   (con o sin encabezado)

Cada fotograma se calcula solo a partir de su número (posiciones, cámara y
estela), así que el video se reparte en tramos iguales y cada tramo lo dibuja
un proceso independiente. Al final los tramos se unen sin recodificar.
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
    ARCHIVO_CSV="Orbitas.csv",
    VELOCIDAD=10.0,              # unidades de tiempo simulado por segundo de video
    T_INICIO=None,              # None = desde la primera fila
    T_FINAL=3000,               # None = hasta la última fila
    # Aspecto de los cuerpos
    COLORES=["#ff3d5a", "#3dff9a", "#3db4ff", "#ffe83d", "#ff9a3d", "#c63dff",
             "#3dfff0", "#ff3dd8"],
    RADIO_NUCLEO=0.007,         # radio del núcleo, fracción del ancho de pantalla
    CAPAS_HALO=1,               # capas del resplandor (0 = sin halo)
    OPACIDAD_HALO=0.11,
    # Estelas
    ESTELA_S=0.25,              # segundos de VIDEO que dura la estela (None = infinita)
    GROSOR_ESTELA=1.5,
    ESTELA_BRILLO=True,         # estela extra, más ancha y tenue
    ESTELA_SEGMENTOS=5,        # más = degradado más suave, más lento
    # Cámara
    MARGEN=0.15,
    ANCHO_MIN=4.0,
    SOLO_ZOOM_OUT=False,
    SUAVIZADO_S=1.5,
    LIMITE=20.0,                # vista de -LIMITE a +LIMITE en y (None = cámara automática)
    # Extras
    MOSTRAR_TIEMPO=True,
    DECIMALES_TIEMPO=1,
    FONDO="#000000",
    PAUSA_FINAL=1.0,            # segundos congelados al final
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
        primera = f.readline()
    try:
        float(primera.split(",")[0])
        saltar = 0
    except ValueError:
        saltar = 1                                  # había encabezado
    d = np.loadtxt(ruta, delimiter=",", skiprows=saltar, ndmin=2, encoding="utf-8-sig")
    if d.shape[1] < 3 or (d.shape[1] - 1) % 2:
        raise ValueError(f"El CSV tiene {d.shape[1]} columnas; se esperan 1 + 2*N "
                         "(t, x1, y1, x2, y2, ...).")
    if len(d) < 4:
        raise ValueError("Se necesitan al menos 4 filas para interpolar.")
    if not np.isfinite(d).all():
        raise ValueError("Hay valores nan/inf en el CSV.")
    if np.any(np.diff(d[:, 0]) <= 0):
        raise ValueError("La columna de tiempo debe ser estrictamente creciente.")
    n = (d.shape[1] - 1) // 2
    return d[:, 0], d[:, 1:].reshape(len(d), n, 2)


def interpolar(t, pos, tiempos):
    """Posiciones en los instantes `tiempos` (spline cúbica; lineal sin scipy)."""
    plano = pos.reshape(len(t), -1)
    try:
        from scipy.interpolate import CubicSpline
        out = CubicSpline(t, plano, axis=0)(tiempos)
    except ImportError:
        out = np.stack([np.interp(tiempos, t, plano[:, j]) for j in range(plano.shape[1])], axis=1)
    return out.reshape(len(tiempos), pos.shape[1], 2)


def suavizar(a, ventana):
    """Media móvil centrada (ventana impar) para arreglos 1D o 2D."""
    if ventana <= 1:
        return a
    h = ventana // 2
    a2 = a if a.ndim == 2 else a[:, None]
    p = np.pad(a2, ((h, h), (0, 0)), mode="edge")
    k = np.ones(ventana) / ventana
    out = np.stack([np.convolve(p[:, j], k, mode="valid") for j in range(a2.shape[1])], axis=1)
    return out if a.ndim == 2 else out[:, 0]


def maximo_movil(a, ventana):
    from numpy.lib.stride_tricks import sliding_window_view
    h = ventana // 2
    return sliding_window_view(np.pad(a, (h, h), mode="edge"), ventana).max(axis=1)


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

    def _preparar_datos(self):
        p, config, fps = self.p, self.mn.config, self.fps
        t, pos_raw = cargar_csv(p)
        t0 = t[0] if p["T_INICIO"] is None else max(p["T_INICIO"], t[0])
        t1 = t[-1] if p["T_FINAL"] is None else min(p["T_FINAL"], t[-1])
        if t1 <= t0:
            raise ValueError("T_FINAL debe ser mayor que T_INICIO (y estar dentro del CSV).")
        duracion = (t1 - t0) / p["VELOCIDAD"]
        F = max(2, int(round(duracion * fps)) + 1)
        tiempos = np.linspace(t0, t1, F)
        pos = interpolar(t, pos_raw, tiempos)
        n = pos.shape[1]

        # ---- cámara: centro y ancho para cada fotograma ----
        ventana = max(1, int(p["SUAVIZADO_S"] * fps))
        ventana += (ventana + 1) % 2                          # forzar impar
        aspecto = config.frame_width / config.frame_height
        centro = suavizar((pos.min(axis=1) + pos.max(axis=1)) / 2, ventana)
        dx = np.abs(pos[:, :, 0] - centro[:, None, 0]).max(axis=1)
        dy = np.abs(pos[:, :, 1] - centro[:, None, 1]).max(axis=1)
        ancho = np.maximum(2 * np.maximum(dx, dy * aspecto) * (1 + p["MARGEN"]), p["ANCHO_MIN"])
        if p["SOLO_ZOOM_OUT"]:
            ancho = np.maximum.accumulate(ancho)
        ancho = suavizar(maximo_movil(ancho, ventana), ventana)
        if p["LIMITE"] is not None:                           # cámara fija
            centro = np.zeros((F, 2))
            ancho = np.full(F, 2 * p["LIMITE"] * aspecto)

        paso = np.linalg.norm(np.diff(pos, axis=0), axis=2) / ancho[:-1, None]
        self.mov = float(np.percentile(paso.max(axis=1), 99))  # fracción del ancho por fotograma

        # Coordenadas de pantalla (el grosor de línea de Manim no cambia con el zoom)
        q = (pos - centro[:, None, :]) * (config.frame_width / ancho)[:, None, None]
        q = np.concatenate([q, np.zeros(q.shape[:-1] + (1,))], axis=-1)
        self.pantalla = np.ascontiguousarray(q.transpose(1, 0, 2))     # (cuerpos, fotogramas, 3)
        self.tiempos = tiempos
        self.N, self.n = F, n
        self.filas, self.duracion = len(t), duracion
        self.total = (F - 1) + max(1, int(round(p["PAUSA_FINAL"] * fps)))

    def _cuerpo(self, color):
        mn, p = self.mn, self.p
        r = p["RADIO_NUCLEO"] * mn.config.frame_width
        capas = [mn.Dot(radius=r * (1 + 0.9 * k), color=color,
                        fill_opacity=p["OPACIDAD_HALO"], stroke_width=0)
                 for k in range(p["CAPAS_HALO"], 0, -1)]
        return mn.VGroup(*capas,
                         mn.Dot(radius=r, color=color, stroke_width=0),
                         mn.Dot(radius=r * 0.5, color=mn.WHITE, stroke_width=0))

    def _estela(self, color, ancho, opacidad_max):
        mn = self.mn
        return [mn.VMobject(stroke_color=color, stroke_width=ancho,
                            stroke_opacity=opacidad_max * (self.segs == 1 and self.largo is None
                                                           or (j + 0.5) / self.segs),
                            cap_style=mn.CapStyleType.BUTT)
                for j in range(self.segs)]

    def _texto_tiempo(self, texto):
        mn = self.mn
        return mn.Text(texto, font_size=26, color=mn.GRAY_B).to_corner(mn.UL, buff=0.35)

    def _crear_objetos(self):
        mn, p = self.mn, self.p
        fps = self.fps
        self.largo = max(1, int(round(p["ESTELA_S"] * fps))) if p["ESTELA_S"] else None
        self.segs = 1 if self.largo is None else max(1, min(int(p["ESTELA_SEGMENTOS"]), self.largo))
        colores = [p["COLORES"][k % len(p["COLORES"])] for k in range(self.n)]
        self.halos = ([self._estela(c, p["GROSOR_ESTELA"] * 3.5, 0.22) for c in colores]
                      if p["ESTELA_BRILLO"] else [])
        self.estelas = [self._estela(c, p["GROSOR_ESTELA"], 1.0) for c in colores]
        self.cuerpos = [self._cuerpo(c) for c in colores]
        self.camara.reset()
        self.fondo = self.camara.pixel_array.copy()
        self.texto, self.etiqueta = None, None

    def indice(self, cuadro):
        return min(cuadro, self.N - 1)

    def dibujar(self, cuadro):
        i = self.indice(cuadro)
        inicio = 0 if self.largo is None else max(0, i - self.largo)
        bordes = np.round(np.linspace(inicio, i, self.segs + 1)).astype(int)

        objetos = []
        for k in range(self.n):
            trayecto = self.pantalla[k]
            for grupo in ([self.halos[k]] if self.halos else []) + [self.estelas[k]]:
                for j in range(self.segs):
                    a, b = bordes[j], bordes[j + 1]
                    if b > a:
                        grupo[j].set_points_as_corners(trayecto[a:b + 1])
                    else:
                        grupo[j].clear_points()
                objetos.extend(grupo)
        for k, g in enumerate(self.cuerpos):
            g.move_to(self.pantalla[k, i])
        objetos.extend(self.cuerpos)

        if self.p["MOSTRAR_TIEMPO"]:
            texto = f"t = {self.tiempos[i]:.{self.p['DECIMALES_TIEMPO']}f}"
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
    if os.name != "nt" and tarea["prioridad"] == "baja":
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
            filas=anim.filas, cuerpos=anim.n, duracion=anim.duracion, mov=anim.mov,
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


def _lanzar(tarea, carpeta, nombre, prioridad):
    ruta = carpeta / f"tarea_{nombre}.json"
    ruta.write_text(json.dumps(tarea), encoding="utf-8")
    entorno = dict(os.environ, PYTHONUTF8="1", OMP_NUM_THREADS="1",
                   OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    opciones = {}
    if os.name == "nt":
        opciones["creationflags"] = subprocess.CREATE_NO_WINDOW
        clase = {"baja": subprocess.BELOW_NORMAL_PRIORITY_CLASS,
                 "alta": subprocess.HIGH_PRIORITY_CLASS}.get(prioridad, 0)
        opciones["creationflags"] |= clase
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


def renderizar(calidad="-qm", n_procesos=None, prioridad="baja", prioridad_baja=None,
               carpeta_salida="videos", nombre="NCuerpos2D",
               conservar_temporales=False, solo_estimar=False, **ajustes):
    """
    Renderiza en paralelo y devuelve la ruta del video.

    calidad        "-ql", "-qm", "-qh", "-qp" o "-qk" (igual que en Manim)
    n_procesos     None = automático (deja capacidad libre en el equipo)
    prioridad      "baja", "normal" o "alta": a quién atiende Windows primero
    prioridad_baja (antiguo) True = "baja", False = "normal"
    solo_estimar   True = solo calcula cuánto tardaría
    **ajustes      cualquier clave de PARAMETROS (PHI_GRADOS=40, ...)
    """
    calidad = "-q" + str(calidad).lstrip("-").removeprefix("q")
    if calidad not in CALIDADES:
        raise ValueError(f"Calidad no válida. Opciones: {', '.join(CALIDADES)}")
    if prioridad_baja is not None:
        prioridad = "baja" if prioridad_baja else "normal"
    prioridad = str(prioridad).lower()
    if prioridad not in ("baja", "normal", "alta"):
        raise ValueError('prioridad debe ser "baja", "normal" o "alta".')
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
                prioridad=prioridad)
    try:
        _uso_equipo()                       # primera lectura de CPU (siempre 0)
        panel.mensaje("Paso 1/3: calibrando (leo el CSV y dibujo fotogramas de prueba)...")
        t0 = time.time()
        muestras = 12
        prueba = _lanzar(dict(base, modo="calibrar", media="media_cal", muestras=muestras),
                         carpeta, "calibracion", prioridad)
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
            f"{prioridad}",
            f" Prueba: {cal['por_cuadro'] * 1000:.0f} ms por fotograma en un proceso",
            f" ESTIMADO INICIAL: entre {_hms(minimo)} y {_hms(maximo)}",
            f" (en un solo proceso serían unos {_hms(arranque + total * cal['por_cuadro'])})",
            "=" * 66,
        ]
        if cal["mov"] > 0.02:
            panel.encabezado.insert(-1, f" AVISO: se mueve {100 * cal['mov']:.1f} % del ancho por "
                                         f"fotograma (>2 %): baja VELOCIDAD o usa más fps.")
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
                    carpeta, f"{k:03d}", prioridad)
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
        sys.exit("Este archivo se usa desde Jupyter: from render_paralelo_2d import renderizar")
    try:
        _trabajador(sys.argv[1])
    except Exception:
        traceback.print_exc()
        sys.exit(1)
