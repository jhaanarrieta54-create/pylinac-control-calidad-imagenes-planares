# Control de calidad de imagen planar con Pylinac

**Examen de Física Médica: análisis automático de fantomas planares (Leeds TOR, SNC kV-QA, SNC MV-QA y Las Vegas) con el módulo *Planar Imaging* de [pylinac](https://pylinac.readthedocs.io/en/latest/planar_imaging.html).**

Este repositorio reúne todo el trabajo:

- **El código**: `planar_phantom_v2.py`, un solo script que analiza los cuatro fantomas, mide bajo contraste, alto contraste (rMTF) y uniformidad, y compara contra una línea base.
- **El fundamento teórico**: [`fundamento_teorico.md`](fundamento_teorico.md) (conceptos básicos y fantoma Leeds TOR) y [`fundamento_teorico_v2.md`](fundamento_teorico_v2.md) (física a fondo de la versión 2).
- **Los resultados** que obtuve al ejecutar el script en mi computadora (Windows, Python 3.12, pylinac 3.50.0): imágenes analizadas y reportes PDF de cada fantoma.

---

## Índice

1. [Cómo ejecutarlo en Windows (Python 3.12)](#1-cómo-ejecutarlo-en-windows-python-312)
2. [Qué hace el script](#2-qué-hace-el-script)
3. [Mis resultados](#3-mis-resultados)
4. [Interpretación rápida](#4-interpretación-rápida)
5. [Fundamento teórico](#5-fundamento-teórico)
6. [Estructura del repositorio](#6-estructura-del-repositorio)
7. [Referencias](#7-referencias)

---

## 1. Cómo ejecutarlo en Windows (Python 3.12)

En Windows conviene usar el lanzador `py` para elegir exactamente Python 3.12 (pylinac puede fallar al instalarse en versiones más nuevas de Python).

**Paso 1. Comprobar que Python 3.12 está instalado**

```powershell
py -3.12 --version
```

Si no aparece, instalarlo desde [python.org](https://www.python.org/downloads/windows/) marcando *Add Python to PATH*.

**Paso 2. Instalar pylinac (una sola vez)**

```powershell
py -3.12 -m pip install pylinac
```

(o, equivalente, `py -3.12 -m pip install -r requirements.txt`)

**Paso 3. Descargar este repositorio**

Botón verde **Code → Download ZIP**, descomprimir y abrir la carpeta en VS Code o en una terminal. También se puede clonar:

```powershell
git clone https://github.com/jhaanarrieta54-create/pylinac-control-calidad-imagenes-planares.git
cd pylinac-control-calidad-imagenes-planares
```

**Paso 4. Ejecutar el script**

```powershell
py -3.12 planar_phantom_v2.py
```

La primera vez necesita internet: pylinac descarga las imágenes demo de cada fantoma. Al terminar aparecen en la misma carpeta:

| Archivo | Contenido |
|---|---|
| `resultado_<fantoma>.png` | Imagen del fantoma con las ROIs marcadas + gráficas de contraste y rMTF |
| `reporte_<fantoma>.pdf` | Reporte oficial de pylinac con todos los resultados |

y en la terminal se imprime una tabla resumen con el veredicto PASA/FALLA de cada fantoma.

**Para usar imágenes reales del hospital** basta con cambiar la lista `ANALISIS` al inicio del script:

```python
ANALISIS = [
    {"fantoma": LasVegas, "imagen": r"C:\examen\lasvegas.dcm"},
    {"fantoma": SNCMV,    "imagen": r"C:\examen\snc_mv.dcm"},
]
```

Si las ROIs salen desplazadas o giradas, poner `INVERTIR = True`.

---

## 2. Qué hace el script

`planar_phantom_v2.py` hace, para cada fantoma de la lista:

1. **Carga y analiza** la imagen con `analyze()` usando tres umbrales:
   - `UMBRAL_BAJO_CONTRASTE = 0.05`: contraste mínimo de una ROI de bajo contraste.
   - `UMBRAL_ALTO_CONTRASTE = 0.5`: rMTF mínima para que una ROI de alto contraste pase.
   - `UMBRAL_VISIBILIDAD = 100`: visibilidad mínima (criterio de Rose) para que una ROI "se vea".
2. **Bajo contraste**: contraste, CNR y visibilidad de cada ROI, y cuántas se ven.
3. **Alto contraste**: rMTF al 80 %, 50 % y 30 % (lp/mm). Avisa si el fantoma no tiene pares de líneas (Las Vegas).
4. **Uniformidad**: PIU (*percent integral uniformity*).
5. **Línea base**: compara MTF50 (±10 %), ROIs vistas (−1) y PIU (±2 puntos) contra los valores de referencia y da un veredicto PASA/FALLA.
6. **Guarda** `resultado_<fantoma>.png` y `reporte_<fantoma>.pdf`, y muestra las figuras.

---

## 3. Mis resultados

Ejecución del 2 de diciembre de 2026 en Windows con VS Code, Python 3.12 y **pylinac 3.50.0**, sobre las imágenes demo de pylinac.

### 3.1 Resumen

| Fantoma | Tipo | Contraste mediano | CNR mediano | ROIs bajo contraste vistas | MTF 80 % | MTF 50 % | MTF 30 % |
|---|---|---|---|---|---|---|---|
| Leeds TOR | kV | 0.11 | 10.1 | **10 de 18** | 1.14 | **1.63** | 1.79 |
| SNC kV-QA | kV | 0.17 | 69.5 | **4 de 4** | 1.03 | **1.70** | 2.32* |
| SNC MV-QA | MV (EPID) | 0.21 | 81.2 | **3 de 4** | 0.26 | **0.47** | 0.76 |
| Las Vegas | MV (EPID) | 0.01 | 7.6 | **12 de 20** | — | — | — |

MTF en lp/mm. Las Vegas no tiene pares de líneas, por eso no tiene alto contraste.
\* En el SNC kV el grupo de 2.4 lp/mm supera la frecuencia de Nyquist del detector (≈1.93 lp/mm), así que el MTF30 de 2.32 no es físico (ver [`fundamento_teorico_v2.md`](fundamento_teorico_v2.md)).

El MTF50 y las ROIs vistas coinciden exactamente con la línea base del script (que se tomó de estas mismas imágenes demo), así que los cuatro fantomas quedan dentro de tolerancia.

### 3.2 Leeds TOR (kV)

![Resultado Leeds TOR](resultado_LeedsTOR.png)

Reporte completo: [`reporte_LeedsTOR.pdf`](reporte_LeedsTOR.pdf)

### 3.3 SNC kV-QA (kV)

![Resultado SNC kV](resultado_SNCkV.png)

Reporte completo: [`reporte_SNCkV.pdf`](reporte_SNCkV.pdf)

### 3.4 SNC MV-QA (MV, EPID)

![Resultado SNC MV](resultado_SNCMV.png)

Reporte completo: [`reporte_SNCMV.pdf`](reporte_SNCMV.pdf)

### 3.5 Las Vegas (MV, EPID)

![Resultado Las Vegas](resultado_LasVegas.png)

Reporte completo: [`reporte_LasVegas.pdf`](reporte_LasVegas.pdf)

En cada figura: a la izquierda el fantoma con las ROIs (verde = se ve, rojo = no se ve), en el centro el contraste y CNR de las ROIs de bajo contraste con la línea del umbral 0.05, y a la derecha la rMTF con la línea del 50 %.

---

## 4. Interpretación rápida

- **Bajo contraste**: una ROI "se ve" cuando su visibilidad de Rose supera 100, no por la línea de 0.05. Por eso en el Leeds TOR algunas ROIs cerca de 0.05 salen verdes y otras rojas.
- **kV frente a MV**: las imágenes MV (EPID) tienen mucho menos contraste del sujeto y peor resolución. Se ve en la MTF50: ≈1.6–1.7 lp/mm en kV frente a 0.47 lp/mm en MV.
- **Las Vegas** solo evalúa contraste-detalle (agujeros de distinto diámetro y profundidad). Para el alto contraste en MV se usa el SNC MV-QA; por eso el hospital usa los dos.
- **Control de calidad**: lo importante no es el valor absoluto sino que se mantenga dentro de la tolerancia de la línea base medida en la puesta en marcha. Una caída de la MTF50 indica pérdida de resolución (foco, detector, movimiento); menos ROIs vistas indica más ruido o menos contraste.

La explicación completa está en el fundamento teórico.

---

## 5. Fundamento teórico

| Documento | Contenido |
|---|---|
| [`fundamento_teorico.md`](fundamento_teorico.md) | Formación de la imagen planar, contraste, CNR, criterio de Rose, MTF, PIU, el fantoma Leeds TOR, el algoritmo de pylinac, resultados del Leeds TOR, preguntas de repaso para el examen y capturas de la ejecución |
| [`fundamento_teorico_v2.md`](fundamento_teorico_v2.md) | Física de la versión 2: imagen MV y EPID, modelo de Rose a fondo, contraste-detalle del Las Vegas, MTF (Nyquist, pico-valle), qué mide realmente la PIU, línea base y tolerancias |

---

## 6. Estructura del repositorio

Todo está en la carpeta principal (sin subcarpetas) para que las imágenes se vean bien en GitHub.

```
.
├── README.md                     # esta portada: cómo ejecutar y resultados
├── requirements.txt              # dependencias (pylinac, matplotlib)
├── planar_phantom_v2.py          # SCRIPT PRINCIPAL: 4 fantomas + línea base
├── planar_phantom.py             # versión 1 (solo Leeds TOR)
├── fundamento_teorico.md         # teoría básica + Leeds TOR
├── fundamento_teorico_v2.md      # teoría de la versión 2
├── generar_figuras.py            # genera las figuras 01–06
├── generar_figuras_v2.py         # genera las figuras 09–13
├── resultado_*.png               # MIS RESULTADOS: imagen analizada de cada fantoma
├── reporte_*.pdf                 # MIS RESULTADOS: reporte PDF de cada fantoma
├── 01_… a 13_….png               # figuras del fundamento teórico
└── captura_*.png                 # capturas de la ejecución de la versión 1
```

---

## 7. Referencias

1. Kerns, J. *pylinac: Planar Imaging module documentation.* https://pylinac.readthedocs.io/en/latest/planar_imaging.html
2. Klein, E. E. et al. (2009). *Task Group 142 report: Quality assurance of medical accelerators.* Medical Physics, 36(9), 4197–4212.
3. Herman, M. G. et al. (2001). *Clinical use of electronic portal imaging: AAPM Task Group 58.* Medical Physics, 28(5), 712–737.
4. Rose, A. (1948). *The sensitivity performance of the human eye on an absolute scale.* JOSA, 38(2), 196–208.
5. Bushberg, J. T. et al. *The Essential Physics of Medical Imaging.* Lippincott Williams & Wilkins.
