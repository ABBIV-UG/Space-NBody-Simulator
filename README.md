# Space N-Body Simulator

Simulador de N cuerpos bajo atracción gravitatoria, escrito en C++ con animaciones en Python (Manim). Proyecto de la materia de Métodos Numéricos, Universidad de Guanajuato.

![Vista previa de la versión 3D](docs/vista_previa_3d.gif)

- **2D:** el mismo simulador con tres integradores: Euler, Runge-Kutta 4 (RK4) y Velocity Verlet.
- **3D:** solo con Velocity Verlet.
- **Salida:** archivos CSV con las posiciones y, en 2D, también con la energía.

## Contenido

- [Estructura](#estructura)
- [Requisitos](#requisitos)
- [Compilar y ejecutar](#compilar-y-ejecutar)
- [Cómo definir una simulación](#cómo-definir-una-simulación)
- [Formato de los CSV](#formato-de-los-csv)
- [Integradores](#integradores)
- [Animación](#animación)
- [Gráficas de energía](#gráficas-de-energía)
- [Limitaciones](#limitaciones)

## Estructura

```
Bodies-Euler/      2D con Euler
Bodies-RK4/        2D con Runge-Kutta 4
Bodies-Verlet/     2D con Velocity Verlet
Bodies-Verlet3D/   3D con Velocity Verlet
docs/              imágenes de este README
```

Cada carpeta es independiente y contiene:

| Archivo | Contenido |
|---|---|
| `include/` | Declaración de la clase `Bodies` y de las funciones |
| `sources/` | Física, integrador y escritura de los CSV |
| `main*.cpp` | Programas con distintas condiciones iniciales |
| `render_paralelo*.py` | Generador del video |
| `Animacion.ipynb` | Notebook para animar (y, en 2D, graficar la energía) |

Programas disponibles:

| Programa | Sistema | CSV que genera |
|---|---|---|
| `main_critico.cpp` (2D) | Cuerpo central y 3 partículas. Es la prueba para comparar integradores | `Orbitas.csv`, `Energy.csv` |
| `main_Euler.cpp`, `main_RK4.cpp`, `main.cpp` (Verlet) | Cuerpo central y 100 asteroides en 10 anillos | `Cuerpos2D_Euler.csv`, `Cuerpos2D_RK4.csv`, `Cuerpos2D.csv` en Verlet (revisa el nombre en `Output_positions`) |
| `main_3D.cpp` | 3 cuerpos de masa 1 | `Cuerpos3D.csv` |
| `main_esfera.cpp` | Cuerpo central y 50 partículas en planos distintos | `Cuerpos_3D.csv` |
| `main_anillos.cpp` | Cuerpo central y 240 partículas en 6 anillos | `Cuerpos_3D.csv` |

## Requisitos

- Compilador de C++17 (por ejemplo, `g++`).
- Para animar y graficar: Python 3.9 o posterior, Jupyter, `numpy`, `manim` (Community), `matplotlib` y `pandas`.
- Opcionales: `scipy` (interpolación más suave en 2D) y `psutil` (muestra el uso de CPU y RAM).

```bash
pip install numpy manim matplotlib pandas scipy psutil jupyter
```

Manim puede necesitar dependencias del sistema; consulta su [guía de instalación](https://docs.manim.community/en/stable/installation.html).

## Compilar y ejecutar

Entra a la carpeta que quieras usar y compila **un solo `main`** junto con el archivo de `sources/`. El integrador se elige según la carpeta.

```bash
# RK4
cd Bodies-RK4
g++ -std=c++17 -O2 -Iinclude main_critico.cpp sources/Bodies_RK4.cpp -o sim

# Euler
cd Bodies-Euler
g++ -std=c++17 -O2 -Iinclude main_critico.cpp sources/Bodies_Euler.cpp -o sim

# Velocity Verlet 2D
cd Bodies-Verlet
g++ -std=c++17 -O2 -Iinclude main_critico.cpp sources/Bodies.cpp -o sim

# Velocity Verlet 3D
cd Bodies-Verlet3D
g++ -std=c++17 -O2 -Iinclude main_anillos.cpp sources/Bodies_3D.cpp -o sim
```

Ejecuta con `./sim` (en Windows, `.\sim.exe`). Los CSV se crean en la carpeta desde la que ejecutas y **se sobrescriben** si ya existen. Algunos pesan decenas o cientos de MB.

## Cómo definir una simulación

Las unidades son adimensionales, con **G = 1**.

### 1. Crear los cuerpos

```cpp
// 2D
Bodies(masa, x, y, vx, vy, h);

// 3D
Bodies(masa, x, y, z, vx, vy, vz, h);
```

`h` es el paso de tiempo. Usa el mismo valor en todos los cuerpos: la columna de tiempo del CSV se calcula con el `h` del primero.

### 2. Guardarlos, inicializar y simular

Ejemplo completo en 2D: una órbita circular.

```cpp
#include "Proyecto.hpp"   // en 3D: "Proyecto_3D.hpp"

int main(){
    const double h = 0.01;
    const double M = 1000.0;
    const double r = 10.0;
    const double v = std::sqrt(M / r);   // velocidad circular

    std::vector<Bodies> cuerpos;
    cuerpos.emplace_back(M,    0.0, 0.0, 0.0, 0.0, h);
    cuerpos.emplace_back(1e-3, r,   0.0, 0.0, v,   h);

    // Obligatorio: aceleración inicial, con TODOS los cuerpos ya en el vector
    for (Bodies& c : cuerpos){
        c.Inicializate_Acceleration(cuerpos);
    }

    // 5000 filas, archivo "Orbitas.csv", 6 decimales, con Energy.csv
    Output_positions(cuerpos, 5000, "Orbitas", 6, true);
}
```

También puedes crear cada cuerpo por separado y agregarlo con `cuerpo.add_Body(cuerpos)`.

### Funciones principales

| Función | Qué hace |
|---|---|
| `Inicializate_Acceleration(cuerpos)` | Calcula la aceleración inicial. Euler y Verlet la necesitan antes del primer paso |
| `Output_positions(...)` | Ejecuta la simulación completa y escribe los CSV |
| `Time_step(cuerpos)` | Avanza un paso. `Output_positions` ya la llama |
| `Kinetic_energy(cuerpos)`, `Potential_energy(cuerpos)` | Energía total del sistema (funciones libres, solo 2D) |
| `Show_state()` | Imprime posición, velocidad y masa de un cuerpo (en 3D no imprime `z`) |

### `Output_positions`

```cpp
// 2D
Output_positions(cuerpos, filas, nombre, decimales, exportar_energia);
// 3D (no exporta energía)
Output_positions(cuerpos, filas, nombre, decimales);
```

| Parámetro | Por defecto | Descripción |
|---|---|---|
| `filas` | `100000` | Filas del CSV, incluida la de `t = 0`. El tiempo final es `(filas - 1) * h` |
| `nombre` | `"Cuerpos2D"` / `"Cuerpos3D"` | Nombre del archivo, **sin** `.csv` |
| `decimales` | `12` | Decimales que se escriben |
| `exportar_energia` | `false` | Solo 2D. Con `true` crea además `Energy.csv` |

## Formato de los CSV

Separados por comas, **sin encabezado**, con una fila por paso. Los cuerpos aparecen en el orden en que se agregaron al vector.

**Posiciones 2D:** `1 + 2N` columnas.

```
t, x1, y1, x2, y2, ..., xN, yN
```

**Posiciones 3D:** `1 + 3N` columnas.

```
t, x1, y1, z1, x2, y2, z2, ..., xN, yN, zN
```

**Energía (`Energy.csv`, solo 2D):**

```
t, cinética, potencial, total
```

Las velocidades y las masas no se exportan.

Para leerlos en Python:

```python
import numpy as np

datos = np.loadtxt("Orbitas.csv", delimiter=",")
t = datos[:, 0]
pos = datos[:, 1:].reshape(len(t), -1, 2)   # usa 3 en la versión 3D
x_cuerpo_2 = pos[:, 1, 0]                   # [fila, cuerpo, coordenada]

energia = np.loadtxt("Energy.csv", delimiter=",")
```

## Integradores

| Método | Actualización | Orden | Evaluaciones de fuerza por paso |
|---|---|---|---|
| Euler explícito | `x += h·v`, `v += h·a` (con los valores anteriores) | 1 | 1 |
| RK4 | Promedio ponderado de 4 pendientes del sistema completo | 4 | 4 |
| Velocity Verlet | `x += h·v + h²·a/2`, `v += h·(a + a_nueva)/2` | 2 | 1 |

Las tres versiones 2D comparten la interfaz; cambia el contenido de `Time_step`. Para probar otro integrador, basta con reescribir esa función.

### Comparación

Sistema de `main_critico.cpp`: `h = 0.3`, tiempo final cercano a 1000.

![Error relativo de la energía](docs/error_energia.png)

| | Euler | RK4 | Velocity Verlet |
|---|---|---|---|
| Error relativo máximo de la energía | 95 % | 5.6 % | 0.092 % |
| Comportamiento de la energía | Crece | Decrece | Oscila |

RK4 es el más preciso al principio, pero su error se acumula. Velocity Verlet es simpléctico y mantiene el error acotado, por eso es el usado en la versión 3D.

## Animación

Compila y ejecuta la simulación primero. Después, desde la misma carpeta (en el notebook o en un script):

```python
# 2D
from render_paralelo_2d import renderizar
video = renderizar(calidad="-ql", ARCHIVO_CSV="Orbitas.csv")

# 3D
from render_paralelo import renderizar
video = renderizar(calidad="-ql", ARCHIVO_CSV="Cuerpos_3D.csv")
```

El video se guarda en `videos/`. En los notebooks 2D la llamada a `renderizar` está comentada.

- **Calidad:** `-ql` (480p15), `-qm` (720p30), `-qh` (1080p60), `-qp` (1440p60), `-qk` (4K60).
- **Estimar el tiempo sin renderizar:** `renderizar(solo_estimar=True)`.
- **Procesos en paralelo:** `n_procesos=4`.

### Cómo funciona

1. **Calibración:** lee el CSV y dibuja unos fotogramas de prueba para estimar la duración.
2. **Render en paralelo:** reparte los fotogramas en tramos y cada proceso de Python dibuja uno. Esto es posible porque cada fotograma depende solo de su número.
3. **Unión:** junta los tramos en un MP4 sin recodificar.

### Parámetros más útiles

Se pasan a `renderizar`; la lista completa está en `PARAMETROS`, al inicio de cada archivo.

| 2D | Efecto |
|---|---|
| `VELOCIDAD` | Unidades de tiempo simulado por segundo de video |
| `T_INICIO`, `T_FINAL` | Intervalo de la simulación que se anima |
| `LIMITE` | Tamaño de la vista fija; `None` activa la cámara automática |
| `ESTELA_S`, `COLORES` | Duración de la estela y colores |

Los valores por defecto de `VELOCIDAD`, `T_FINAL` y `LIMITE` son distintos en la carpeta de Verlet. Para los anillos de 100 asteroides conviene, por ejemplo, `LIMITE=40, VELOCIDAD=10`.

| 3D | Efecto |
|---|---|
| `DURACION_AUTO` | Duración del video en segundos |
| `FILAS_POR_SEGUNDO` | Velocidad fija (reemplaza a la duración) |
| `FILA_INICIO`, `FILAS_A_ANIMAR` | Parte del CSV que se anima |
| `PHI_GRADOS`, `THETA_GRADOS` | Ángulos de la cámara |
| `ESTELA_S`, `COLORES` | Duración de la estela y colores |

### Usar otro animador

Cualquier herramienta sirve si lee el [formato de los CSV](#formato-de-los-csv). El lector está en la función `cargar_csv`, que además acepta archivos con encabezado.

## Gráficas de energía

Ejecuta un programa 2D con `exportar_energia = true` (como `main_critico.cpp`) y abre `Animacion.ipynb` en la misma carpeta. La celda de gráficas lee `Energy.csv` y muestra la energía cinética, potencial y total. Cada ejecución sobrescribe `Energy.csv`.

## Limitaciones

- Paso de tiempo fijo.
- No hay suavizado ni detección de colisiones: si dos cuerpos se acercan demasiado, las fuerzas crecen sin límite y los resultados dejan de ser válidos.
- El costo crece con el cuadrado del número de cuerpos.
- La versión 3D no exporta la energía.

## Autor

Abraham Heli Viramontes Bermudez, Universidad de Guanajuato.

## Licencia

Distribuido bajo la GNU General Public License v3.0. Consulta [LICENSE](LICENSE).
