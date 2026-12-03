# Control de calidad de imagen planar con Pylinac

**Examen de Física Médica · Análisis automático de fantomas planares kV y MV (Leeds TOR, SNC kV-QA, SNC MV-QA y Las Vegas) con el módulo *Planar Imaging* de [pylinac](https://pylinac.readthedocs.io/en/latest/planar_imaging.html): fundamento físico, explicación de cada estudio, de cada imagen y de cada reporte, y resultados propios.**

Autor: Jhaan Gabriel Arrieta · Ejecución: 2 de diciembre de 2026 · Windows, Python 3.12, pylinac 3.50.0

---

## Resumen

En radioterapia guiada por imagen (IGRT) el paciente se posiciona con imágenes planares tomadas en el propio acelerador: imágenes **kV** del sistema de imagen de a bordo e imágenes **MV** del EPID (detector portal que usa el haz de tratamiento). Si la calidad de esas imágenes se degrada, se pierde precisión en la localización del blanco y, con ella, en la dosis entregada. Por eso los protocolos AAPM **TG-142** y **TG-58** exigen controles periódicos de **contraste, ruido, resolución espacial y uniformidad**, comparados con una **línea base**.

En este trabajo se usa el script `planar_phantom_v2.py` para analizar con pylinac **cuatro fantomas**, elegidos porque cada uno responde una pregunta física distinta:

| Estudio | Haz | Pregunta física que responde | Mi resultado |
|---|---|---|---|
| **Leeds TOR** | kV | ¿Qué contraste mínimo y qué detalle mínimo resuelve el panel kV? | 10/18 discos vistos · MTF50 = 1.63 lp/mm |
| **SNC kV-QA** | kV | Lo mismo con el fantoma del fabricante usado en el hospital, con barras hasta 2.4 lp/mm | 4/4 vistos · MTF50 = 1.70 lp/mm |
| **SNC MV-QA** | MV (EPID) | ¿Qué resolución espacial tiene el EPID con el haz de tratamiento? | 3/4 vistos · MTF50 = 0.47 lp/mm |
| **Las Vegas** | MV (EPID) | ¿Cómo depende la detectabilidad del **tamaño** y del **contraste** del objeto en MV (contraste-detalle)? | 12/20 vistos · sin alto contraste |

Los cuatro quedan dentro de tolerancia respecto a la línea base. La diferencia de un factor ≈ 3.5 en MTF50 entre kV y MV, y los contrastes diez veces menores del Las Vegas, se explican con la física de la interacción de los fotones con la materia, del ruido cuántico y del detector, que se desarrolla en este documento.

---

## Índice

**Parte 1. Cómo ejecutar el trabajo**
- [1.1 Instalación y ejecución en Windows (Python 3.12)](#11-instalación-y-ejecución-en-windows-python-312)
- [1.2 Qué hace el script, paso a paso](#12-qué-hace-el-script-paso-a-paso)
- [1.3 Qué archivos genera](#13-qué-archivos-genera)

**Parte 2. Fundamento físico**
- [2.1 Contexto clínico: por qué controlar la calidad de imagen](#21-contexto-clínico-por-qué-controlar-la-calidad-de-imagen)
- [2.2 Formación de la imagen planar](#22-formación-de-la-imagen-planar)
- [2.3 Parámetros de calidad de imagen](#23-parámetros-de-calidad-de-imagen)
- [2.4 Física de la imagen MV y del EPID](#24-física-de-la-imagen-mv-y-del-epid)
- [2.5 Ruido cuántico y detectabilidad: el modelo de Rose a fondo](#25-ruido-cuántico-y-detectabilidad-el-modelo-de-rose-a-fondo)
- [2.6 Contraste-detalle](#26-contraste-detalle-la-física-del-fantoma-las-vegas)
- [2.7 Alto contraste: la MTF a fondo](#27-alto-contraste-la-mtf-a-fondo)
- [2.8 Uniformidad: qué mide realmente la PIU](#28-uniformidad-qué-mide-realmente-la-piu)
- [2.9 Cómo trabaja pylinac (algoritmo)](#29-cómo-trabaja-pylinac-algoritmo)

**Parte 3. Por qué cada estudio y qué significa cada resultado**
- [3.1 Por qué cuatro fantomas](#31-por-qué-cuatro-fantomas)
- [3.2 Cómo leer cualquier imagen de resultado](#32-cómo-leer-cualquier-imagen-de-resultado)
- [3.3 Cómo leer cualquier reporte PDF](#33-cómo-leer-cualquier-reporte-pdf)
- [3.4 Estudio 1: Leeds TOR (kV)](#34-estudio-1-leeds-tor-kv)
- [3.5 Estudio 2: SNC kV-QA (kV)](#35-estudio-2-snc-kv-qa-kv)
- [3.6 Estudio 3: SNC MV-QA (MV, EPID)](#36-estudio-3-snc-mv-qa-mv-epid)
- [3.7 Estudio 4: Las Vegas (MV, EPID)](#37-estudio-4-las-vegas-mv-epid)
- [3.8 Los cuatro estudios comparados](#38-los-cuatro-estudios-comparados)

**Parte 4. Control de calidad e interpretación**
- [4.1 Línea base, tolerancias y TG-142](#41-línea-base-tolerancias-y-tg-142)
- [4.2 Qué falla físicamente cuando cambia cada métrica](#42-qué-falla-físicamente-cuando-cambia-cada-métrica)
- [4.3 Conclusiones](#43-conclusiones)

**Parte 5. Preparación del examen**
- [5.1 Preguntas de repaso](#51-preguntas-de-repaso)

**Parte 6. Anexos**
- [6.1 Archivos del repositorio](#61-archivos-del-repositorio)
- [6.2 Capturas de la ejecución de la versión 1](#62-capturas-de-la-ejecución-de-la-versión-1)
- [6.3 Referencias](#63-referencias)

---
# Parte 1. Cómo ejecutar el trabajo

## 1.1 Instalación y ejecución en Windows (Python 3.12)

En Windows conviene usar el lanzador `py` para elegir exactamente Python 3.12, porque algunas dependencias de pylinac fallan al instalarse en versiones más nuevas de Python.

**Paso 1. Comprobar que Python 3.12 está instalado**

```powershell
py -3.12 --version
```

Si no aparece, instalarlo desde [python.org](https://www.python.org/downloads/windows/) marcando *Add Python to PATH*.

**Paso 2. Instalar pylinac (una sola vez)**

```powershell
py -3.12 -m pip install pylinac
```

(equivalente: `py -3.12 -m pip install -r requirements.txt`)

**Paso 3. Descargar este repositorio** con el botón verde **Code → Download ZIP**, descomprimir y abrir la carpeta en VS Code o en una terminal.

**Paso 4. Ejecutar el script**

```powershell
py -3.12 planar_phantom_v2.py
```

La primera vez necesita internet, porque pylinac descarga las imágenes demo de cada fantoma. Para analizar imágenes reales del hospital basta con cambiar la lista `ANALISIS` al inicio del script:

```python
ANALISIS = [
    {"fantoma": LasVegas, "imagen": r"C:\examen\lasvegas.dcm"},
    {"fantoma": SNCMV,    "imagen": r"C:\examen\snc_mv.dcm"},
]
```

Si las ROIs salen desplazadas o giradas, se pone `INVERTIR = True` (la imagen tiene la escala de grises invertida respecto a lo que pylinac espera).

## 1.2 Qué hace el script, paso a paso

Para cada fantoma de la lista `ANALISIS`, `planar_phantom_v2.py`:

| Paso | Qué hace | Por qué (física) |
|---|---|---|
| 1. `analyze()` | Detecta el fantoma, su centro, tamaño y giro, y coloca todas las ROIs | Las ROIs se definen relativas al fantoma, así el análisis funciona aunque esté desplazado o la distancia cambie ([2.9](#29-cómo-trabaja-pylinac-algoritmo)) |
| 2. Bajo contraste | Para cada disco o agujero: contraste, CNR y visibilidad; cuenta cuántos "se ven" | Mide la **detectabilidad**: si el ruido cuántico permite distinguir objetos de poco contraste ([2.3](#23-parámetros-de-calidad-de-imagen), [2.5](#25-ruido-cuántico-y-detectabilidad-el-modelo-de-rose-a-fondo)) |
| 3. Alto contraste | rMTF de cada grupo de pares de líneas y frecuencias al 80, 50 y 30 %. Avisa si el fantoma no tiene barras | Mide la **resolución espacial**: el detalle más fino que el sistema transfiere ([2.7](#27-alto-contraste-la-mtf-a-fondo)) |
| 4. Uniformidad | PIU del peor ROI | En la práctica mide el **ruido relativo** ([2.8](#28-uniformidad-qué-mide-realmente-la-piu)) |
| 5. Línea base | Compara MTF50 (±10 %), ROIs vistas (−1) y PIU (±2 puntos) con los valores de referencia y da PASA/FALLA | TG-142 controla la **estabilidad** respecto a la puesta en marcha ([4.1](#41-línea-base-tolerancias-y-tg-142)) |
| 6. Salidas | Guarda `resultado_<fantoma>.png` y `reporte_<fantoma>.pdf`, muestra las figuras e imprime una tabla resumen | Documentar el control, como exige cualquier programa de garantía de calidad |

Parámetros de la sección `CONFIGURACION` y su significado:

| Parámetro | Valor | Significado físico |
|---|---|---|
| `UMBRAL_BAJO_CONTRASTE` | 0.05 | Contraste de Michelson de referencia; se dibuja como línea horizontal en la gráfica de bajo contraste |
| `UMBRAL_VISIBILIDAD` | 100 | Visibilidad de Rose mínima para que una ROI cuente como "vista". **Es el que decide verde o rojo** |
| `UMBRAL_ALTO_CONTRASTE` | 0.5 | rMTF mínima para que un grupo de barras pase (criterio del 50 %) |
| `SSD` | "auto" | Distancia fuente-fantoma; fija la escala mm/píxel |
| `INVERTIR` | False | Invertir la escala de grises si la imagen viene al revés |
| `LINEA_BASE`, `TOL_*` | ver script | Valores de referencia y tolerancias del control |
| `AUTOR`, `EQUIPO` | texto | Aparecen en la cabecera del PDF |

## 1.3 Qué archivos genera

| Archivo | Contenido | Dónde se explica |
|---|---|---|
| `resultado_<fantoma>.png` | Figura con tres paneles: fantoma con ROIs, bajo contraste y rMTF | [3.2](#32-cómo-leer-cualquier-imagen-de-resultado) |
| `reporte_<fantoma>.pdf` | Reporte oficial de pylinac (2 o 3 páginas) | [3.3](#33-cómo-leer-cualquier-reporte-pdf) |
| Salida en la terminal | Tablas por ROI, comparación con línea base y resumen final | [3.4](#34-estudio-1-leeds-tor-kv) a [3.7](#37-estudio-4-las-vegas-mv-epid) |

---
# Parte 2. Fundamento físico

## 2.1 Contexto clínico: ¿por qué controlar la calidad de imagen?

En radioterapia moderna el paciente se posiciona con **radioterapia guiada por imagen (IGRT)**: antes de tratar, se adquieren imágenes planares kV (sistema de imagen montado en el acelerador) o MV (EPID, *Electronic Portal Imaging Device*, que usa el propio haz de tratamiento) y se comparan con las referencias de la planificación (DRR). Si la calidad de imagen se degrada (más ruido, menos contraste, menos resolución), la localización de estructuras óseas, marcadores fiduciales o tejidos blandos pierde exactitud, y con ello la precisión de la dosis entregada.

Por eso los protocolos internacionales, en particular el **AAPM TG-142** (control de calidad de aceleradores lineales) y el **AAPM TG-58** (uso clínico de EPID), recomiendan pruebas periódicas de calidad de imagen planar que incluyen **resolución espacial, contraste, ruido y uniformidad**, comparando siempre con una **línea base** obtenida en la aceptación del equipo.

Hacer estas pruebas "a ojo" (contar cuántos discos se ven) es subjetivo y depende del observador, del monitor y de la ventana de visualización. Pylinac automatiza el análisis y da números reproducibles.

## 2.2 Formación de la imagen planar

### 2.2.1 Atenuación de los rayos X

Una imagen planar es un mapa 2D de la intensidad transmitida a través del objeto. Para un haz monoenergético estrecho se cumple la ley de **Beer-Lambert**:

$$
I = I_0 \, e^{-\int \mu(x)\,dx}
$$

donde $I_0$ es la intensidad incidente y $\mu$ el coeficiente lineal de atenuación del material. El **contraste** en la imagen aparece porque distintos materiales (o espesores) atenúan de forma distinta.

### 2.2.2 kV frente a MV

| | Imagen kV (≈ 70–140 kVp) | Imagen MV (≈ 6 MV) |
|---|---|---|
| Interacción dominante | Efecto fotoeléctrico ($\propto Z^3/E^3$) y Compton | Casi solo Compton (depende de la densidad electrónica, no de $Z$) |
| Contraste hueso/tejido | Alto | Bajo |
| Ruido / dosis | Menor dosis para buena imagen | Mayor dosis, imagen más "plana" |
| Uso | Posicionamiento diario (kV 2D, CBCT) | Verificación portal, posicionamiento |

Por esta física, un mismo fantoma da **menos discos visibles en MV que en kV**, y por eso pylinac tiene clases distintas para fantomas kV y MV.

### 2.2.3 El detector de panel plano

Los paneles modernos son de **silicio amorfo (a-Si)** con conversión indirecta: un centelleador (CsI:Tl o Gd₂O₂S) convierte los rayos X en luz y una matriz de fotodiodos y transistores (TFT) convierte la luz en carga, que se digitaliza píxel a píxel. El tamaño del píxel, el espesor del centelleador (dispersión de la luz) y el ruido electrónico limitan la resolución y el contraste que veremos en las pruebas.

La imagen demo analizada aquí tiene **768 × 1024 píxeles** con **3.86 píxeles/mm** (≈ 0.26 mm por píxel). La máxima frecuencia que puede representar el muestreo (**frecuencia de Nyquist**) es:

$$
f_N = \frac{1}{2\,\Delta x} \approx \frac{1}{2 \times 0.259\ \text{mm}} \approx 1.9\ \text{lp/mm}
$$

Esto explica por qué el último grupo de barras analizado (1.8 lp/mm) ya casi no se resuelve (ver sección 3.4.6). *(Este valor es una estimación a partir del tamaño de píxel de la imagen.)*

## 2.3 Parámetros de calidad de imagen

### 2.3.1 Contraste

El contraste mide cuánto se diferencia la señal de un objeto de la de su fondo. Existen varias definiciones; pylinac usa por defecto la de **Michelson** para las regiones de bajo contraste:

$$
C_{\text{Michelson}} = \frac{I_{\max} - I_{\min}}{I_{\max} + I_{\min}}
$$

donde, para cada disco, los dos valores son la señal media del disco (ROI) y la señal media de las **ROIs de referencia de fondo** (LCR). Varía entre 0 (sin diferencia) y 1.

Otras definiciones disponibles en pylinac (parámetro `low_contrast_method`):

- **Weber**: $C = \dfrac{|I_{\text{obj}} - I_{\text{fondo}}|}{I_{\text{fondo}}}$, adecuada para un objeto pequeño sobre un fondo grande.
- **Ratio**: $C = I_{\text{obj}} / I_{\text{fondo}}$.
- **RMS**: desviación cuadrática media de la señal normalizada.

### 2.3.2 Ruido, SNR y CNR

El **ruido** es la fluctuación aleatoria de la señal; se cuantifica con la desviación estándar $\sigma$ de los píxeles dentro de una ROI. Su origen principal es cuántico (estadística de Poisson de los fotones detectados), más ruido electrónico del panel.

- **Relación señal-ruido**: $\text{SNR} = \dfrac{\bar{I}}{\sigma}$
- **Relación contraste-ruido**: $\text{CNR} = \dfrac{C}{\sigma}$

Un objeto puede tener contraste distinto de cero y aun así no verse si el ruido lo "tapa". Por eso el CNR es más representativo de la detectabilidad que el contraste solo.

### 2.3.3 Visibilidad: el criterio de Rose

Albert Rose (1948) mostró que la detectabilidad de un objeto depende no solo de su contraste y del ruido, sino también de su **tamaño**: un objeto grande integra más fotones y se detecta con menor contraste. Pylinac implementa una **visibilidad** basada en este modelo:

$$
V = \frac{C \,\sqrt{A}}{\sigma} = \frac{C\,\sqrt{\pi r^2}}{\sigma}
$$

donde $r$ es el radio de la ROI y $A$ su área.

> **Punto clave para el examen.** En pylinac 3.x, una ROI de bajo contraste se considera **"vista"** (círculo **verde**) cuando su visibilidad supera el umbral `visibility_threshold` (por defecto **100**). El número "*Low contrast ROIs seen*" es la cantidad de ROIs que cumplen esa condición. El parámetro `low_contrast_threshold = 0.05` es el umbral de **contraste** que se dibuja como línea horizontal en la gráfica, pero **el color verde/rojo lo decide la visibilidad**.
>
> Ejemplo real de este análisis: la ROI **LC10** tiene contraste 0.057 (> 0.05) pero visibilidad 67.6 (< 100), por eso sale **roja** aunque su punto quede ligeramente por encima de la línea de 0.05.

### 2.3.4 Resolución espacial y MTF

La resolución espacial es la capacidad de separar dos objetos pequeños próximos. Se describe con:

- **PSF** (*point spread function*): imagen de un punto.
- **LSF** (*line spread function*): imagen de una línea.
- **MTF** (*modulation transfer function*): fracción de la modulación (contraste) del objeto que el sistema transfiere a la imagen en función de la frecuencia espacial $f$. Formalmente, $\text{MTF}(f) = |\mathcal{F}\{\text{LSF}\}(f)|$, normalizada a 1 en $f = 0$.

La frecuencia espacial se expresa en **pares de líneas por milímetro (lp/mm)**: un par de líneas es una barra opaca más un espacio; 1 lp/mm significa barras de 0.5 mm separadas 0.5 mm.

Con patrones de barras no se calcula la MTF "verdadera" sino una **MTF relativa (rMTF)**. Para cada grupo de barras se mide la modulación con Michelson, usando el máximo y el mínimo de la ROI:

$$
M(f) = \frac{I_{\max}(f) - I_{\min}(f)}{I_{\max}(f) + I_{\min}(f)}
\qquad
\text{rMTF}(f) = \frac{M(f)}{M(f_{\text{menor}})}
$$

Es decir, se normaliza al grupo de barras más gruesas (0.5 lp/mm), que por eso vale 1.0. A medida que las barras se hacen más finas, el sistema las "emborrona" y la rMTF cae. El indicador habitual es la frecuencia a la que la rMTF cae al **50 %** (**MTF50**). En pylinac, un grupo de barras **pasa** si su rMTF ≥ `high_contrast_threshold` (0.5 por defecto).

### 2.3.5 Uniformidad (PIU)

La **uniformidad integral porcentual** (*Percent Integral Uniformity*, la misma idea que usa el ACR en CT) mide cuán homogénea es la señal:

$$
\text{PIU} = 100 \left(1 - \frac{I_{\max} - I_{\min}}{I_{\max} + I_{\min}}\right)
$$

Pylinac la calcula en cada ROI de bajo contraste usando los percentiles 1 y 99 como $I_{\min}$ e $I_{\max}$ (para no depender de un píxel aislado) y reporta el **peor valor** (el mínimo). Un 100 % sería una señal perfectamente uniforme.

## 2.4 Física de la imagen MV y del EPID

### 2.4.1 Contraste de sujeto: de Beer-Lambert a una fórmula útil

Considera un objeto de espesor $t$ con coeficiente $\mu_o$ dentro de un fondo de coeficiente $\mu_f$ (por ejemplo, un agujero de profundidad $t$ en una placa: el "objeto" es aire, $\mu_o \approx 0$). Las intensidades transmitidas detrás del fondo y detrás del objeto son:

$$
I_f = I_0\,e^{-\mu_f L}, \qquad I_o = I_0\,e^{-\mu_f (L-t) - \mu_o t}
$$

El **contraste de sujeto** (Weber) es:

$$
C_s = \frac{I_o - I_f}{I_f} = e^{(\mu_f-\mu_o)\,t} - 1 \;\approx\; \Delta\mu \cdot t \qquad (\text{si } \Delta\mu\,t \ll 1)
$$

**Conclusión clave:** para objetos de poco contraste, el contraste es proporcional a la **diferencia de coeficientes de atenuación** y al **espesor**. Toda la diferencia entre kV y MV está en $\Delta\mu$.

### 2.4.2 Por qué en MV el contraste es mucho menor (ejemplo numérico)

Coeficientes másicos del aluminio (tablas NIST de Hubbell y Seltzer, densidad 2.70 g/cm³):

| Energía | $\mu/\rho$ (cm²/g) | $\mu$ (cm⁻¹) | Contraste de un agujero de 1 mm |
|---|---|---|---|
| 60 keV (energía típica de un haz kV) | 0.278 | 0.750 | $\approx 0.075 \Rightarrow$ **7.5 %** |
| 2 MeV (energía media aproximada de un haz de 6 MV) | 0.0432 | 0.117 | $\approx 0.012 \Rightarrow$ **1.2 %** |

El mismo detalle tiene unas **6 veces menos contraste en MV**. El motivo físico:

- A 60 keV todavía contribuye el **efecto fotoeléctrico**, cuya sección eficaz crece como $Z^{3\text{–}4}/E^3$: separa mucho materiales de distinto número atómico.
- A 1–2 MeV domina casi por completo el **efecto Compton**, cuya probabilidad por electrón es casi independiente de $Z$. Entonces $\mu \propto \rho_e$ (densidad electrónica) y los materiales solo se diferencian por su densidad. La **producción de pares** ($\propto Z^2$) empieza por encima de 1.022 MeV pero en un haz de 6 MV es una contribución pequeña.

Por eso el fantoma MV (Las Vegas) tiene contrastes de 0.3 % a 4 % (ver sección 2.6), mientras que el Leeds TOR kV llega al 41 %. **No se pueden comparar los números de bajo contraste entre kV y MV**: cada modalidad necesita su propia línea base.

### 2.4.3 El efecto de la radiación dispersa

Parte de los fotones que llegan al detector fueron dispersados en el fantoma. Si $S$ es la señal dispersa y $P$ la primaria, la dispersión añade una señal casi uniforme que **reduce el contraste**:

$$
C = \frac{C_s}{1 + \text{SPR}}, \qquad \text{SPR} = \frac{S}{P}
$$

En imagen portal la gran distancia entre fantoma y panel (el panel está a ≈ 150 cm de la fuente y el fantoma a ≈ 100 cm) reduce la fracción de dispersión que alcanza el detector (efecto de **separación de aire**), pero no la elimina.

### 2.4.4 Cómo está construido un EPID y qué lo limita

Un EPID de silicio amorfo (el que mide el fantoma Las Vegas y el SNC MV-QA) tiene, de arriba abajo:

1. **Placa metálica de ≈ 1 mm de cobre.** Los fotones de MV casi no interaccionan en un fósforo delgado; la placa los convierte en **electrones secundarios** (por Compton) que luego depositan energía en el fósforo. Actúa como capa de **acumulación (build-up)** y además filtra la dispersión de baja energía.
2. **Pantalla de fósforo de Gd₂O₂S:Tb**, que convierte la energía de los electrones en luz visible.
3. **Matriz de fotodiodos y TFT de a-Si**, que convierte la luz en carga píxel a píxel.

Consecuencias físicas:

- **Eficiencia cuántica muy baja** (del orden de unos pocos por ciento en MV, frente al 50–80 % de un panel kV de CsI). La mayoría de los fotones atraviesan el detector sin ser registrados. El número de fotones efectivamente detectados es el "**sumidero cuántico**" que fija el ruido (sección 2.5), y por eso las imágenes MV necesitan más dosis para un CNR aceptable.
- **Peor resolución**: los electrones secundarios recorren milímetros en el cobre y el fósforo antes de frenarse, y la luz se dispersa lateralmente en el fósforo. Ambos efectos ensanchan la PSF.
- El **foco del acelerador** (la mancha donde los electrones golpean el blanco) mide del orden de 1–2 mm, mucho más que el foco de un tubo de rayos X kV (≈ 0.4–1.2 mm). Esto añade penumbra geométrica (sección 2.7.3).

El panel kV, en cambio, usa **CsI:Tl en columnas**: los cristales en forma de aguja guían la luz hacia el fotodiodo (como fibras ópticas) y dispersan mucho menos. Eso, junto con el foco pequeño, explica que la MTF50 kV (≈ 1.6–1.7 lp/mm) sea **más de tres veces** la MTF50 MV (0.47 lp/mm) en las imágenes demo.

## 2.5 Ruido cuántico y detectabilidad: el modelo de Rose a fondo

### 2.5.1 Estadística de Poisson

Si en un área $A$ se detectan en promedio $N = \Phi A$ fotones ($\Phi$ = fluencia de fotones detectados por unidad de área), el número fluctúa según Poisson:

$$
\sigma_N = \sqrt{N}, \qquad \text{SNR} = \frac{N}{\sigma_N} = \sqrt{N}
$$

Como $N$ es proporcional a la dosis (UM en el linac, mAs en kV):

$$
\text{SNR} \propto \sqrt{\text{dosis}}, \qquad \text{CNR} \propto \sqrt{\text{dosis}}
$$

**Para duplicar el CNR hay que cuadruplicar la dosis.** Esto explica por qué una línea base solo vale si la adquisición se repite siempre con las mismas UM o mAs.

### 2.5.2 Derivación del criterio de Rose

Un disco de área $A$ con contraste $C$ produce un exceso de cuentas $\Delta N = C\,\Phi A$ respecto al fondo. El ruido del fondo en esa misma área es $\sqrt{\Phi A}$. El cociente es la **SNR de Rose**:

$$
k = \frac{\Delta N}{\sigma} = \frac{C\,\Phi A}{\sqrt{\Phi A}} = C\sqrt{\Phi A}
$$

Rose (1948) encontró que un observador humano detecta el objeto con seguridad cuando $k \gtrsim 5$ (valores entre 3 y 5 según el autor). Tres consecuencias directas:

1. **Tamaño**: $k \propto \sqrt{A} \propto d$. Un disco el doble de grande se ve con la mitad de contraste.
2. **Dosis**: $k \propto \sqrt{\Phi}$. Más dosis permite ver contrastes menores.
3. **Contraste umbral**: $C_{\min} = \dfrac{k}{d\sqrt{\pi\Phi/4}}$, es decir, $C_{\min}\cdot d = \text{constante}$. Esta es la **recta de Rose** del diagrama contraste-detalle (sección 2.6).

![Simulación del criterio de Rose](10_simulacion_rose.png)

*Figura 10. Simulación (no es una imagen de pylinac): mismo ruido en los nueve paneles, contraste decreciente hacia abajo y tamaño creciente hacia la derecha. Los discos con SNR de Rose ≈ 4 prácticamente desaparecen; con SNR ≥ 16 se ven sin dudar. Observa que la diagonal (C = 0.06 con r = 3, C = 0.03 con r = 6, C = 0.015 con r = 12) tiene la misma SNR y una detectabilidad parecida.*

### 2.5.3 La visibilidad de pylinac frente a la SNR de Rose

En imagen digital el ruido se mide por píxel. Si el ruido es **blanco** (sin correlación entre píxeles), con $n = A/a$ píxeles de área $a$ y ruido relativo por píxel $\sigma_{\text{rel}} = 1/\sqrt{\Phi a}$:

$$
\frac{C}{\sigma_{\text{rel}}}\sqrt{n} = C\sqrt{\Phi a}\,\sqrt{\frac{A}{a}} = C\sqrt{\Phi A} = k
$$

Es decir, **"CNR por píxel × √(número de píxeles)" es exactamente la SNR de Rose**, y no depende del tamaño del píxel. Esta es la idea de la fórmula de pylinac (ver código `pylinac/core/contrast.py`):

$$
V = \frac{C\,\sqrt{\pi r^2}}{\sigma}
$$

con $r$ el radio de la ROI en píxeles y $\sigma$ la desviación estándar de los píxeles de la ROI. Pero hay tres diferencias con la $k$ ideal de Rose, y por eso el umbral es **100** y no 5:

1. **Contraste de Michelson y no de Weber.** Para contraste pequeño, $C_{\text{Michelson}} \approx C_{\text{Weber}}/2$.
2. **$\sigma$ absoluta sobre la imagen normalizada**, no ruido relativo: pylinac pone la imagen entre 0 y 1 (`ground()` y `normalize()`), así que $V$ depende del nivel de gris medio de la ROI.
3. **Ruido real no blanco.** El emborronamiento del detector correlaciona el ruido entre píxeles vecinos; la $\sigma$ por píxel subestima entonces el ruido a la escala del disco, y $V$ sale mucho mayor que la $k$ que percibe el ojo. Además el observador humano no es ideal (ruido interno, monitor, ventana).

*Interpretación (inferida del código y de los datos, no declarada por pylinac):* el umbral 100 es un **valor práctico** para que el conteo automático se parezca al conteo visual, no una constante física. Por eso el script lo expone como parámetro: si cambias de detector o de fantoma, el umbral apropiado puede ser otro, y lo importante es **usar siempre el mismo** al comparar con la línea base.

> **Para el examen:** $V$ depende del radio de la ROI, del ruido y del contraste. Si aumentas el tamaño de las ROIs (`roi_size_factor`), $V$ aumenta y "se ven" más discos sin que la imagen haya cambiado. Otra razón para fijar todos los parámetros al medir la línea base.

## 2.6 Contraste-detalle: la física del fantoma Las Vegas

### 2.6.1 Diseño del fantoma

El Las Vegas es una placa con **agujeros de distinto diámetro y profundidad**. Según 2.1, la **profundidad** fija el contraste ($C \approx \Delta\mu\, t$) y el **diámetro** fija el área $A$. Así el fantoma muestrea una matriz contraste × tamaño. En pylinac tiene 20 ROIs agrupadas en cinco tamaños (diámetros de ROI medidos en la imagen demo, plano del isocentro):

| Diámetro de ROI | ROIs | Vistas (V > 100) | Contraste más bajo visto |
|---|---|---|---|
| 12.7 mm | 3 | **3** | 0.0030 (V = 105.9) |
| 7.2 mm | 5 | **4** | 0.0067 |
| 5.4 mm | 5 | **3** | 0.0136 |
| 3.2 mm | 5 | **2** | 0.0249 |
| 1.4 mm | 2 | **0** | ninguno (V = 37.6 y 43.6) |
| **Total** | **20** | **12** | |

Lectura física: **cuanto más pequeño es el agujero, más contraste necesita para verse**. Con 12.7 mm basta un 0.3 %; con 3.2 mm hace falta ≈ 2.5 %; con 1.4 mm ni el 3 % es suficiente.

### 2.6.2 El diagrama contraste-detalle

![Diagrama contraste-detalle del Las Vegas](09_contraste_detalle_lasvegas.png)

*Figura 9. Contraste de cada ROI del Las Vegas demo frente a su diámetro, en escala log-log. Puntos azules: vistas; cruces naranjas: no vistas. La línea discontinua es $V = 100$ con el ruido mediano de las ROIs: $C = 100\,\sigma/(\sqrt{\pi}\,r)$.*

En escala log-log la curva umbral es una **recta de pendiente −1**, porque $C_{\min} \propto 1/d$ (sección 2.5.2). Las ROIs por encima de la recta se ven y las de abajo no. Las pocas que no cumplen exactamente la recta lo hacen porque cada ROI tiene su propio ruido (la recta usa el mediano).

En los objetos más pequeños (1.4 mm) aparece además un efecto que Rose no incluye: **el emborronamiento** (MTF finita) reduce el contraste medido de los detalles cercanos al límite de resolución. Por eso, en un diagrama contraste-detalle real, la curva umbral se curva hacia arriba para tamaños pequeños.

### 2.6.3 Por qué el Las Vegas no mide alto contraste

El alto contraste requiere un **patrón periódico de frecuencia conocida** (pares de líneas) para poder construir la rMTF en función de la frecuencia. Los agujeros del Las Vegas son objetos aislados, no periódicos: su visibilidad mezcla contraste, ruido y resolución en un solo número. Por eso pylinac no define ROIs de alto contraste para esta clase y el script imprime "NO EVALUADO". El EPID se completa con el **SNC MV-QA**, que sí tiene pares de líneas.

## 2.7 Alto contraste: la MTF a fondo

### 2.7.1 La MTF de un sistema es el producto de las MTF de sus etapas

La imagen se forma en una cadena de procesos, y cada uno emborrona con su propia PSF. Como la imagen es la convolución del objeto con todas esas PSF, y la transformada de Fourier convierte convoluciones en productos (teorema de convolución):

$$
\text{MTF}_{\text{sistema}}(f) = \text{MTF}_{\text{foco}}(f)\cdot \text{MTF}_{\text{conversión}}(f)\cdot \text{MTF}_{\text{píxel}}(f)\cdots
$$

Consecuencia: **la etapa peor domina**. Mejorar un componente que ya es bueno casi no cambia el resultado.

| Etapa | Qué emborrona | Más importante en |
|---|---|---|
| Foco (fuente) | Penumbra geométrica | MV (foco de 1–2 mm) |
| Placa de cobre | Alcance de los electrones secundarios | MV |
| Fósforo / centelleador | Dispersión lateral de la luz | MV (Gd₂O₂S) más que kV (CsI en columnas) |
| Apertura del píxel | Promediado dentro del píxel | Ambos |
| Procesado | Filtros de suavizado o realce | Depende del software |

### 2.7.2 Muestreo: apertura del píxel, Nyquist y aliasing

Un píxel de ancho $a$ promedia la señal en ese ancho (una función rectángulo), cuya MTF es:

$$
\text{MTF}_{\text{píxel}}(f) = \left|\frac{\sin(\pi a f)}{\pi a f}\right|
$$

que vale 0.64 en la frecuencia de Nyquist $f_N = 1/(2a)$ y se anula en $f = 1/a$. Por encima de Nyquist aparece **aliasing**: un patrón de frecuencia $f > f_N$ se registra como un patrón falso de frecuencia $2f_N - f$ (efecto moiré). Ese patrón falso sigue teniendo máximos y mínimos, así que **una rMTF medida por encima de Nyquist no significa que el detalle se resuelva**.

Tamaño de píxel en el plano del isocentro de las imágenes demo (pylinac escala el píxel del panel por SAD/SID):

| Fantoma | Píxel (mm) | Nyquist (lp/mm) | Grupo de barras más fino |
|---|---|---|---|
| Leeds TOR (kV) | 0.259 | 1.93 | 1.8 lp/mm (justo debajo) |
| SNC kV-QA (kV) | 0.259 | 1.93 | **2.4 lp/mm (por encima)** |
| SNC MV-QA (MV) | 0.448 | 1.12 | 1.0 lp/mm (justo debajo) |
| Las Vegas (MV) | 0.224 | 2.23 | sin barras |

![rMTF de los tres fantomas con barras](11_rmtf_comparacion_nyquist.png)

*Figura 11. rMTF medida por pylinac en las imágenes demo. Las líneas punteadas verticales son la frecuencia de Nyquist de cada imagen; las horizontales, los niveles 80, 50 y 30 %.*

Observa en la figura 11:

- **Leeds y SNC kV coinciden** en la zona común (ambos son el mismo tipo de panel kV): la MTF es una propiedad del **sistema**, no del fantoma. Esto valida la medida.
- **SNC MV cae mucho antes**: a 0.5 lp/mm ya está por debajo del 50 %.
- El grupo de **2.4 lp/mm del SNC kV** está por encima de Nyquist. Su rMTF (0.276) y la MTF30 = 2.32 lp/mm que se obtiene interpolando hasta ahí **no tienen sentido físico** como resolución con esta imagen. Con un panel de píxel más pequeño (o en modo de alta resolución) sí lo tendrían.

### 2.7.3 Geometría: magnificación y penumbra del foco

Con fuente a distancia $SID$ del detector y objeto a $SOD$ (distancia fuente-objeto), la magnificación es $M = SID/SOD$. Un foco de tamaño $F$ produce una penumbra en el detector:

$$
U_{\text{detector}} = F\,(M - 1), \qquad U_{\text{objeto}} = \frac{F\,(M-1)}{M}
$$

Ejemplo MV: $SOD = 100$ cm, $SID = 150$ cm, $M = 1.5$; con $F = 2$ mm, la penumbra referida al plano del objeto es $2 \times 0.5 / 1.5 \approx 0.67$ mm, del orden del tamaño de una barra a 0.75 lp/mm. Solo con esto ya se explica gran parte de la MTF50 MV ≈ 0.47 lp/mm.

Las frecuencias del fantoma (lp/mm) están definidas **en el plano del fantoma**. En pylinac son etiquetas nominales de cada clase; el parámetro `ssd` no cambia la rMTF, pero sí la escala con la que pylinac busca el fantoma: si el fantoma no está a la distancia supuesta, la detección o la colocación de las ROIs puede fallar. Con `ssd="auto"` pylinac prueba primero en el isocentro (SAD) y, si no encuentra el fantoma, a 5 cm del panel (SID − 50 mm).

### 2.7.4 Barras (onda cuadrada) frente a MTF verdadera (onda senoidal)

La MTF se define con objetos **senoidales**. Los fantomas usan **barras** (onda cuadrada), que contienen la frecuencia fundamental $f$ y armónicos impares $3f, 5f, \dots$ Lo que se mide con barras es la **función de transferencia de contraste (CTF)**, relacionada con la MTF por la serie de Coltman (1954):

$$
\text{CTF}(f) = \frac{4}{\pi}\left[\text{MTF}(f) - \frac{\text{MTF}(3f)}{3} + \frac{\text{MTF}(5f)}{5} - \cdots\right]
$$

Como los armónicos altos se atenúan mucho, a frecuencias medias y altas $\text{CTF} \approx \frac{4}{\pi}\text{MTF}$. Al dividir por el grupo de menor frecuencia, ese factor casi se cancela; por eso la rMTF es útil para **comparar en el tiempo**, aunque no es la MTF absoluta que se mediría con un borde o una rendija.

### 2.7.5 Cómo mide pylinac la modulación: el método pico-valle

Para cada grupo de barras pylinac toma el **máximo y el mínimo absolutos** de los píxeles de la ROI y calcula Michelson (código `pylinac/core/mtf.py`):

$$
M(f) = \frac{\max - \min}{\max + \min}, \qquad \text{rMTF}(f) = \frac{M(f)}{M(f_1)}
$$

![Método pico-valle](12_pico_valle.png)

*Figura 12. Simulación: un patrón de barras emborronado y con ruido. Las líneas naranjas son el máximo y el mínimo que usaría el método pico-valle. A frecuencia alta la modulación cae (0.68 → 0.42).*

Dos consecuencias físicas importantes:

- **El ruido sesga la rMTF hacia arriba.** El máximo de muchos píxeles con ruido gaussiano está unos $3\sigma$ por encima de la media, y el mínimo unos $3\sigma$ por debajo. Aunque las barras estuvieran completamente borradas, se mediría una modulación "de suelo" de aproximadamente $M_{\text{ruido}} \approx 6\sigma/(2\bar I)$. Con el ruido del Leeds demo ($\sigma \approx 0.01$, $\bar I \approx 0.35$), eso da $M \approx 0.09$, es decir, **una rMTF de ≈ 0.1 puede ser solo ruido**. Por eso valores de rMTF muy bajos no se interpretan.
- **Las imágenes más ruidosas parecen "más nítidas"** en los grupos finos. Si una línea base se mide con más dosis que el control mensual, la comparación de los grupos finos queda sesgada.

### 2.7.6 MTF80, MTF50 y MTF30: interpolación y significado

Pylinac obtiene la frecuencia a la que la rMTF cae a un porcentaje $x$ por **interpolación lineal** entre los puntos medidos (función `relative_resolution`). Si el porcentaje pedido es menor que la rMTF más baja medida, tendría que **extrapolar** fuera de los datos, y lo avisa. La función `mtf_seguro()` del script devuelve "fuera del rango medido" en ese caso, porque una extrapolación lineal de una curva que no es lineal no tiene respaldo físico.

| Indicador | Qué describe | Detalle equivalente $1/(2f)$ |
|---|---|---|
| **MTF80** | Fidelidad en estructuras grandes y bordes; sensible a la dispersión de luz y al foco | Detalles grandes |
| **MTF50** | Indicador estándar de nitidez; el más robusto frente al ruido | Detalle "típico" |
| **MTF30** | Cerca del límite de resolución; muy sensible al ruido y a Nyquist | Detalles finos |

Valores de las imágenes demo:

| Fantoma | MTF80 | MTF50 | MTF30 | Detalle a MTF50 |
|---|---|---|---|---|
| Leeds TOR (kV) | 1.14 | **1.63** | 1.79 | 0.31 mm |
| SNC kV-QA (kV) | 1.03 | **1.70** | 2.32 (por encima de Nyquist) | 0.29 mm |
| SNC MV-QA (MV) | 0.26 | **0.47** | 0.76 | 1.06 mm |

La MTF50 es la que se usa en la línea base porque está en la zona de mayor pendiente de la curva (un pequeño cambio físico la mueve claramente) y lejos del suelo de ruido.

## 2.8 Uniformidad: qué mide realmente la PIU

### 2.8.1 Fuentes físicas de no uniformidad

- **Efecto talón** (kV): el ánodo inclinado absorbe más radiación del lado del ánodo, y la intensidad varía a lo largo del eje ánodo-cátodo.
- **Perfil del haz** (MV): "cuernos" del filtro aplanador, o perfil en pico en haces FFF.
- **Respuesta del panel**: cada píxel tiene distinta ganancia y distinta corriente oscura. Se corrige con la **calibración de campo oscuro (offset) y campo plano (ganancia)** y con el mapa de píxeles defectuosos. Si esta calibración envejece, aparece ruido estructurado.
- **Retardo y "ghosting"**: carga atrapada de una imagen anterior que deja un fantasma en la siguiente.

### 2.8.2 La PIU de pylinac es, en la práctica, una medida de ruido

Pylinac calcula la PIU **dentro de cada ROI pequeña** de bajo contraste, con los percentiles 1 y 99. Dentro de una ROI pequeña la señal de fondo es casi constante, así que lo que separa el percentil 1 del 99 es sobre todo el **ruido**. Para ruido gaussiano, $p_{99} - p_{1} \approx 2 \times 2.326\,\sigma$, y entonces:

$$
\text{PIU} = 100\left(1 - \frac{p_{99}-p_1}{p_{99}+p_1}\right) \approx 100\left(1 - 2.326\,\frac{\sigma}{\bar I}\right)
$$

![PIU frente a ruido](13_piu_vs_ruido.png)

*Figura 13. PIU de cada ROI calculada por pylinac frente a la que predice la fórmula anterior usando solo el ruido relativo $\sigma/\bar I$. Los puntos de los cuatro fantomas caen sobre la diagonal.*

Con los datos reales la coincidencia es casi exacta (peor ROI del Leeds: medida 91.8 %, predicha 91.7 %; SNC kV: 98.7 y 98.7; SNC MV: 98.4 y 98.4). **Conclusión:** la PIU de pylinac informa sobre el **ruido relativo**, no sobre gradientes a gran escala como el efecto talón. El Leeds sale con peor PIU (91.8 %) simplemente porque su imagen demo es más ruidosa ($\sigma \approx 0.010$ frente a ≈ 0.0025 en las SNC), no porque el campo sea menos homogéneo. Para evaluar la uniformidad a gran escala haría falta una imagen de campo abierto (sin fantoma) con ROIs repartidas por todo el campo.

## 2.9 Cómo trabaja pylinac (algoritmo)

Cuando se llama a `analyze()`, pylinac sigue estos pasos:

1. **Carga de la imagen** DICOM (o de la demo) como una matriz de valores de píxel, con su tamaño de píxel.
2. **Detección del fantoma**: umbraliza la imagen y detecta bordes; luego busca la región conectada con el tamaño y forma esperados del fantoma. De ella obtiene el **centro**, el **radio** (que fija la escala) y el **ángulo de rotación**.
3. **Inversión** (opcional): si las intensidades están invertidas respecto a lo esperado, se puede forzar con `invert=True`.
4. **Escala por SSD**: con `ssd="auto"` pylinac estima la distancia fuente-superficie; si se conoce, se da en **milímetros**.
5. **Colocación de las ROIs**: todas las posiciones de las ROIs están definidas *relativas* al centro y radio del fantoma (ángulo y distancia), así que se ajustan automáticamente al tamaño, posición y giro reales.
6. **Mediciones**: en cada ROI de bajo contraste calcula señal media, $\sigma$, contraste, CNR y visibilidad; en cada ROI de alto contraste calcula máximo y mínimo para la rMTF; calcula la PIU.
7. **Evaluación**: compara con los umbrales (visibilidad para "vista", rMTF ≥ 0.5 para alto contraste) y asigna colores verde/rojo.
8. **Resultados**: texto (`results()`), datos estructurados (`results_data()`), figuras (`plot_analyzed_image()`, `save_analyzed_image()`) y reporte PDF (`publish_pdf()`).

---

# Parte 3. Por qué cada estudio y qué significa cada resultado

## 3.1 Por qué cuatro fantomas

Un solo fantoma no basta para controlar los dos sistemas de imagen de un acelerador, por tres razones físicas:

1. **kV y MV son físicamente distintos.** En kV domina el efecto fotoeléctrico (∝ Z³/E³) y el contraste es alto; en MV domina el Compton, que depende solo de la densidad electrónica, y el contraste de sujeto es hasta 10 veces menor ([2.2](#22-formación-de-la-imagen-planar), [2.4](#24-física-de-la-imagen-mv-y-del-epid)). Un fantoma diseñado para kV tiene discos y barras que en MV serían invisibles o irresolubles, y al revés.
2. **Resolución y detectabilidad son propiedades distintas.** La resolución (MTF) depende del emborronamiento: foco, dispersión de la luz en el centelleador, tamaño de píxel. La detectabilidad de bajo contraste depende sobre todo del **ruido cuántico**, es decir, de la dosis. Hacen falta patrones distintos para medir cada una: barras periódicas para la MTF y discos o agujeros para el bajo contraste.
3. **El tamaño del objeto importa.** El criterio de Rose dice que el contraste mínimo visible es inversamente proporcional al diámetro del objeto. Solo un fantoma con objetos de varios tamaños (el Las Vegas) permite ver esa dependencia.

Por eso el trabajo combina:

| Sistema | Bajo contraste | Alto contraste | Fantoma |
|---|---|---|---|
| Panel **kV** | Sí | Sí | **Leeds TOR** y **SNC kV-QA** (cada uno cubre ambos aspectos; se usan los dos para comparar y validar) |
| EPID **MV** | Sí (contraste-detalle) | No | **Las Vegas** |
| EPID **MV** | Sí (4 ROIs) | Sí | **SNC MV-QA** |

El control completo del EPID es **Las Vegas + SNC MV-QA**, que es justamente lo que se usa en el hospital.

## 3.2 Cómo leer cualquier imagen de resultado

Cada `resultado_<fantoma>.png` tiene tres paneles (dos en el Las Vegas):

**Panel izquierdo: el fantoma analizado.** Es la imagen DICOM con lo que pylinac detectó dibujado encima.

- **Contorno azul grande**: el borde del fantoma detectado. Si coincide con el fantoma real, la detección de centro, tamaño y giro fue correcta y todas las mediciones son válidas. Si no coincide, ningún número del análisis vale.
- **ROIs de bajo contraste (círculos pequeños)**: **verde = se ve** (visibilidad > 100), **rojo = no se ve**.
- **ROIs de referencia de fondo (círculos azules)**: zonas sin objeto contra las que se calcula el contraste de cada ROI.
- **ROIs de alto contraste (rectángulos sobre las barras)**: verde si rMTF ≥ 0.5, rojo si no.
- **"x" azul**: centro detectado.

**Panel central: *Low-frequency Contrast* (bajo contraste).**

- Eje X: número de ROI (de la más visible a la menos visible por diseño).
- Curva morada (eje izquierdo): **contraste** de Michelson de cada ROI.
- Curva azul con triángulos (eje derecho): **CNR**.
- Línea horizontal morada: el umbral de contraste 0.05.
- En el Las Vegas aparece además la **visibilidad** (estrellas azules, tercer eje) y su umbral 100 (línea azul).
- Por qué importa: muestra **cómo cae la detectabilidad** cuando baja el contraste. Si el CNR sigue la misma forma que el contraste, el ruido es parecido en todas las ROIs.

**Panel derecho: *High-frequency rMTF* (alto contraste).**

- Eje X: frecuencia espacial en pares de líneas por mm (lp/mm). Más lp/mm = barras más finas.
- Eje Y: MTF relativa (1 en el grupo más grueso).
- Línea negra horizontal: rMTF = 0.5. Donde la curva la cruza está el **MTF50**.
- Por qué importa: es la "huella" de la resolución del sistema. Una curva que cae antes significa un sistema más borroso.

## 3.3 Cómo leer cualquier reporte PDF

`publish_pdf()` genera un reporte estándar de pylinac, el formato que se archiva en un programa de control de calidad.

**Página 1. Resultados e imagen analizada.**

| Campo | Qué es | Física / uso |
|---|---|---|
| *Metadata: Autor, Equipo* | Texto de `AUTOR` y `EQUIPO` del script | Trazabilidad: quién midió y en qué equipo. Cambiar `"Tu nombre"` antes de entregar |
| *File* | Ruta de la imagen analizada | Aquí son las imágenes demo de pylinac (`demo_files`) |
| *Median Contrast* | Mediana del contraste de Michelson de las ROIs de bajo contraste | Indica el contraste de sujeto típico del fantoma en esa energía. Depende del fantoma: se compara solo consigo mismo en el tiempo |
| *Median CNR* | Mediana del CNR | Contraste en unidades de ruido. Baja si baja la dosis o empeora el detector |
| *# Low contrast ROIs "seen"* | ROIs con visibilidad > 100 | **Resultado principal de bajo contraste** |
| *Area* | Área del fantoma detectado (mm²) | Control de la detección y de la escala (SSD). Si cambia, el fantoma se detectó mal o la distancia es otra |
| *MTF 80 / 50 / 30 %* | Frecuencias (lp/mm) donde la rMTF cae a esos niveles | **Resultado principal de resolución**. MTF50 es el que se sigue en el tiempo. No aparece en el Las Vegas |
| *Notes* | Texto del script (`"Analisis de fantoma planar"`) | Comentarios del físico |

**Página 2. Gráfica *High-frequency rMTF*** (no existe en el Las Vegas): la curva rMTF completa, igual al panel derecho de la imagen de resultado.

**Página 3 (página 2 en el Las Vegas). Gráfica *Low-frequency Contrast***: contraste y CNR de cada ROI, igual al panel central.

> El reporte **no incluye la PIU ni el veredicto de línea base**; esos los calcula e imprime el script en la terminal.

---
## 3.4 Estudio 1: Leeds TOR (kV)

**Por qué se hace este estudio.** Es el fantoma de referencia para paneles kV. Con una sola imagen mide las dos propiedades que necesita el posicionamiento diario con kV: ver estructuras de poco contraste (tejidos blandos, bordes óseos sutiles) y resolver detalles finos (marcadores fiduciales, bordes de vértebras). Fue el primer estudio del examen y sirve como **validación** del método: sus resultados se comparan con la documentación de pylinac.

**Qué responde físicamente.** ¿Hasta qué contraste llega la detectabilidad del panel kV con esta dosis? ¿Cuál es la frecuencia espacial a la que el sistema transfiere la mitad de la modulación?

**Mi resultado (ejecución propia, pylinac 3.50.0):**

![Resultado Leeds TOR](resultado_LeedsTOR.png)

| Métrica | Valor | Línea base | Tolerancia | Estado |
|---|---|---|---|---|
| ROIs de bajo contraste vistas | **10 de 18** | 10 | −1 | Dentro |
| MTF50 | **1.63 lp/mm** | 1.63 | ±10 % | Dentro |
| Contraste mediano / CNR mediano | 0.11 / 10.1 | — | — | — |
| MTF80 / MTF30 | 1.14 / 1.79 lp/mm | — | — | — |
| Área del fantoma | 17 760.88 mm² | — | — | Detección correcta |

Reporte completo: [`reporte_LeedsTOR.pdf`](reporte_LeedsTOR.pdf). A continuación, el detalle del fantoma y de cada resultado.

### 3.4.1 El fantoma Leeds TOR

El **Leeds TOR** (Leeds Test Object, de Leeds Test Objects Ltd.) es un fantoma circular diseñado para pruebas de calidad de imagen en radiografía y fluoroscopía, y se usa también en paneles kV de aceleradores. Contiene:

- **Discos de bajo contraste** dispuestos en anillo, de contraste decreciente. Pylinac analiza **18 ROIs** (LC0 a LC17), de la más visible a la menos visible.
- **ROIs de referencia de fondo** (LCR0 a LCR3, círculos azules), contra las que se compara cada disco.
- Un bloque central con **grupos de pares de líneas** (patrón de barras de plomo). Pylinac analiza **12 grupos** (HC0 a HC11) de **0.5 a 1.8 lp/mm**: 0.5, 0.56, 0.63, 0.71, 0.8, 0.9, 1.0, 1.12, 1.25, 1.4, 1.6 y 1.8 lp/mm.
- Bordes y marcas que permiten determinar su posición y orientación.

A continuación, la radiografía kV de demostración que incluye pylinac, **antes del análisis**:

![Imagen cruda del fantoma Leeds TOR](01_imagen_cruda.png)

*Figura 1. Imagen kV del fantoma Leeds TOR (archivo demo `leeds.dcm` de pylinac) sin procesar. Se ven el anillo exterior del fantoma, los discos de bajo contraste en círculo, el cuadrado oscuro superior, el bloque central con los patrones de barras y el cuadrado inferior con un agujero.*

Pylinac incluye clases para otros fantomas planares que se usan **exactamente igual**: `LeedsTORBlue`, `StandardImagingQC3` (MV), `StandardImagingQCkV`, `LasVegas` y `ElektaLasVegas` (MV, solo bajo contraste), `DoselabMC2kV`, `DoselabMC2MV`, `SNCkV`, `SNCMV`, `PTWEPIDQC`, `IBAPrimusA`.

Las tablas siguientes vienen del análisis con **pylinac 3.48.0** sobre la imagen demo del Leeds TOR. Son idénticas a mi ejecución con pylinac 3.50.0 (`resultado_LeedsTOR.png` y `reporte_LeedsTOR.pdf`) y a las capturas del [anexo](#62-capturas-de-la-ejecución-de-la-versión-1).

### 3.4.2 Resumen numérico

Salida de `fantoma.results()`:

```
Leeds results:
Median Contrast: 0.11
Median CNR: 10.1
# Low contrast ROIs "seen": 10 of 18
Area: 17760.88 mm^2
MTF 80% (lp/mm): 1.14
MTF 50% (lp/mm): 1.63
MTF 30% (lp/mm): 1.79
```

| Resultado | Valor | Significado |
|---|---|---|
| Contraste mediano | 0.106 | Contraste típico de los 18 discos |
| CNR mediano | 10.1 | Contraste típico respecto al ruido |
| ROIs de bajo contraste vistas | **10 de 18** | Discos que superan el umbral de visibilidad |
| MTF80 | 1.14 lp/mm | Frecuencia a la que la rMTF cae al 80 % |
| **MTF50** | **1.63 lp/mm** | Indicador principal de resolución espacial |
| MTF30 | 1.79 lp/mm | Frecuencia a la que la rMTF cae al 30 % |
| Uniformidad (PIU) | 91.8 % | Peor uniformidad entre las ROIs de bajo contraste |
| Centro del fantoma (x, y) | (508.0, 385.5) px | Posición detectada |
| Área del fantoma | 17 760.9 mm² | Comprobación de escala |

### 3.4.3 Imagen analizada

![Imagen analizada con ROIs](02_imagen_analizada.png)

*Figura 2. Resultado del análisis sobre la imagen.*

Cómo leerla:

- **Círculo azul grande**: contorno del fantoma detectado por pylinac. Que coincida con el borde real del fantoma confirma que la detección (centro, radio y giro) fue correcta.
- **LC0 a LC17** (anillo de círculos pequeños): ROIs de bajo contraste. **Verde = vista**, **rojo = no vista**. Se ven LC0 a LC9 (10 discos, lado derecho) y fallan LC10 a LC17 (8 discos, lado izquierdo).
- **LCR0 a LCR3** (círculos azules pequeños): ROIs de referencia del fondo.
- **HC0 a HC11** (bloque central): grupos de pares de líneas. Verdes pasan; **HC11** (1.8 lp/mm, el más fino) está en rojo porque su rMTF es menor que 0.5.
- La **"x"** azul en el centro marca el centro detectado del fantoma.

### 3.4.4 Bajo contraste

![Gráfica de bajo contraste](03_bajo_contraste.png)

*Figura 3. Contraste (Michelson, eje izquierdo) y CNR (eje derecho) de cada ROI de bajo contraste. La línea horizontal es el umbral de contraste 0.05.*

Ambas curvas decrecen porque cada disco del fantoma está diseñado con menos contraste que el anterior. El CNR sigue la forma del contraste porque el ruido es parecido en todas las ROIs. La curva de contraste cruza la línea de 0.05 entre LC10 y LC11.

Valores por ROI:

| ROI | Contraste | CNR | Visibilidad | ¿Vista? |
|---|---|---|---|---|
| LC0 | 0.413 | 41.2 | 546.7 | Sí |
| LC1 | 0.352 | 43.6 | 579.0 | Sí |
| LC2 | 0.330 | 37.2 | 494.0 | Sí |
| LC3 | 0.315 | 39.0 | 518.2 | Sí |
| LC4 | 0.222 | 22.3 | 296.3 | Sí |
| LC5 | 0.218 | 23.7 | 315.1 | Sí |
| LC6 | 0.202 | 22.5 | 298.7 | Sí |
| LC7 | 0.156 | 16.0 | 211.7 | Sí |
| LC8 | 0.132 | 12.1 | 160.2 | Sí |
| LC9 | 0.080 | 8.1 | 107.4 | Sí |
| LC10 | 0.057 | 5.1 | 67.6 | No |
| LC11 | 0.048 | 4.5 | 59.2 | No |
| LC12 | 0.037 | 3.4 | 44.6 | No |
| LC13 | 0.028 | 2.7 | 35.4 | No |
| LC14 | 0.031 | 2.7 | 36.4 | No |
| LC15 | 0.028 | 2.5 | 32.7 | No |
| LC16 | 0.019 | 1.6 | 21.0 | No |
| LC17 | 0.014 | 1.4 | 18.5 | No |

### 3.4.5 Criterio de visibilidad (Rose)

![Visibilidad de Rose por ROI](06_visibilidad_rose.png)

*Figura 4. Visibilidad de cada ROI de bajo contraste (escala logarítmica) frente al umbral de 100. Esta gráfica no la produce pylinac directamente; se construyó con los valores que pylinac calcula, para mostrar por qué cada disco sale verde o rojo.*

El corte entre "visto" y "no visto" está exactamente entre **LC9 (107.4)** y **LC10 (67.6)**, lo que explica los 10 de 18 discos vistos.

### 3.4.6 Resolución espacial (rMTF)

![Curva rMTF](04_rmtf.png)

*Figura 5. MTF relativa frente a la frecuencia espacial. La línea horizontal es el umbral de 0.5.*

| lp/mm | 0.50 | 0.56 | 0.63 | 0.71 | 0.80 | 0.90 | 1.00 | 1.12 | 1.25 | 1.40 | 1.60 | 1.80 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rMTF | 1.000 | 0.991 | 0.980 | 0.969 | 0.935 | 0.921 | 0.840 | 0.819 | 0.709 | 0.636 | 0.537 | **0.281** |

La rMTF se mantiene por encima de 0.5 hasta 1.6 lp/mm (0.537) y cae a 0.281 en 1.8 lp/mm (falla). Interpolando entre ambos puntos, la **MTF50 = 1.63 lp/mm**: el panel transfiere al menos la mitad de la modulación para detalles de hasta unos **0.31 mm** (medio par de líneas a 1.63 lp/mm).

### 3.4.7 Figura resumen

![Figura resumen](05_resumen.png)

*Figura 6. Figura completa que produce `plot_analyzed_image(show_roi_labels=True)`: imagen analizada, bajo contraste y rMTF juntas. Es la misma ventana que abre el script del examen.*

### 3.4.8 Conclusión del estudio Leeds TOR

El panel kV ve 10 de los 18 discos: el límite está entre un contraste de 0.080 (LC9, visibilidad 107) y 0.057 (LC10, visibilidad 68). Resuelve barras hasta 1.6 lp/mm con más del 50 % de modulación (MTF50 = 1.63 lp/mm, detalles de ≈ 0.31 mm). La caída brusca a 1.8 lp/mm es la esperada al acercarse al límite de Nyquist del píxel (≈ 1.93 lp/mm). Todo coincide con la línea base: **el panel kV está estable**.

## 3.5 Estudio 2: SNC kV-QA (kV)

**Por qué se hace este estudio.** El SNC kV-QA (Sun Nuclear) es el fantoma kV que usa el hospital. Medir el mismo panel kV con un segundo fantoma tiene dos objetivos: **validar** que la MTF es una propiedad del sistema y no del fantoma (si Leeds y SNC kV dan la misma rMTF en las frecuencias comunes, la medida es fiable), y tener una línea base con el fantoma que realmente se usará en el control mensual.

**Qué contiene.** 4 ROIs de bajo contraste (LC0 a LC3, con contrastes de ≈ 0.30 a 0.022) y 4 grupos de pares de líneas de **0.6, 1.2, 1.8 y 2.4 lp/mm**.

**Mi resultado:**

![Resultado SNC kV](resultado_SNCkV.png)

| Métrica | Valor | Línea base | Tolerancia | Estado |
|---|---|---|---|---|
| ROIs de bajo contraste vistas | **4 de 4** | 4 | −1 | Dentro |
| MTF50 | **1.70 lp/mm** | 1.70 | ±10 % | Dentro |
| Contraste mediano / CNR mediano | 0.17 / 69.5 | — | — | — |
| MTF80 / MTF30 | 1.03 / 2.32* lp/mm | — | — | — |
| Área del fantoma | 9 034.52 mm² | — | — | Detección correcta |

Reporte completo: [`reporte_SNCkV.pdf`](reporte_SNCkV.pdf)

**Interpretación de cada panel.**

- *Imagen*: fantoma cuadrado girado 45°, con las 4 ROIs de bajo contraste en verde y los 4 grupos de barras. El contorno azul sigue el borde del fantoma: detección correcta.
- *Bajo contraste*: el contraste cae casi linealmente de 0.30 a ≈ 0.02 en las 4 ROIs y el CNR (de ≈ 120 a ≈ 5) lo sigue exactamente: el ruido es el mismo en todas. Las 4 se ven, incluida LC3 con contraste ≈ 0.02 (por debajo de la línea de 0.05): sus ROIs son más grandes que las del Leeds y el criterio de Rose (visibilidad ∝ C·√A/σ) premia el área. Es el ejemplo perfecto de por qué **el verde/rojo lo decide la visibilidad y no la línea de 0.05**.
- *rMTF*: cae de 1.0 (0.6 lp/mm) a ≈ 0.72 (1.2 lp/mm), ≈ 0.45 (1.8 lp/mm) y 0.276 (2.4 lp/mm). El cruce con 0.5 da **MTF50 = 1.70 lp/mm**, casi igual al Leeds (1.63): el mismo panel da la misma resolución con dos fantomas distintos, lo que **valida la medida**.

\* **Cuidado con el MTF30 = 2.32 lp/mm.** El grupo de 2.4 lp/mm está por encima de la frecuencia de Nyquist del panel (≈ 1.93 lp/mm con píxel de 0.259 mm). Por encima de Nyquist aparece aliasing: el patrón se registra como un patrón falso de otra frecuencia, que sigue teniendo máximos y mínimos, así que la rMTF medida no significa que el detalle se resuelva ([2.7.2](#272-muestreo-apertura-del-píxel-nyquist-y-aliasing)). Ese valor **no es físico** con esta imagen.

**Conclusión.** El panel kV resuelve con más del 50 % de modulación hasta ≈ 1.7 lp/mm y detecta los 4 niveles de contraste. Los resultados concuerdan con el Leeds TOR y con la línea base.

## 3.6 Estudio 3: SNC MV-QA (MV, EPID)

**Por qué se hace este estudio.** El EPID se usa para verificar la posición del paciente con el propio haz de tratamiento (imagen portal). Su resolución es intrínsecamente peor que la del panel kV, por tres razones físicas: el **foco** efectivo del haz MV es mayor (penumbra geométrica), la **placa de cobre** del EPID (≈ 1 mm, necesaria para el equilibrio electrónico) dispersa electrones secundarios que viajan lateralmente, y el **píxel efectivo** es mayor ([2.4](#24-física-de-la-imagen-mv-y-del-epid), [2.7](#27-alto-contraste-la-mtf-a-fondo)). El Las Vegas no tiene pares de líneas, así que este fantoma es el que mide la **resolución del EPID**.

**Qué contiene.** 4 ROIs de bajo contraste (LC0 a LC3) y 4 grupos de barras de **0.1, 0.2, 0.5 y 1.0 lp/mm**: frecuencias diez veces más bajas que las del fantoma kV, elegidas porque un EPID no resuelve mucho más de 1 lp/mm.

**Mi resultado:**

![Resultado SNC MV](resultado_SNCMV.png)

| Métrica | Valor | Línea base | Tolerancia | Estado |
|---|---|---|---|---|
| ROIs de bajo contraste vistas | **3 de 4** | 3 | −1 | Dentro |
| MTF50 | **0.47 lp/mm** | 0.47 | ±10 % | Dentro |
| Contraste mediano / CNR mediano | 0.21 / 81.2 | — | — | — |
| MTF80 / MTF30 | 0.26 / 0.76 lp/mm | — | — | — |
| Área del fantoma | 7 128.28 mm² | — | — | Detección correcta |

Reporte completo: [`reporte_SNCMV.pdf`](reporte_SNCMV.pdf)

Detalle del alto contraste (umbral 0.5):

| ROI | lp/mm | rMTF | Resultado |
|---|---|---|---|
| HC0 | 0.10 | 1.000 | PASA |
| HC1 | 0.20 | 0.889 | PASA |
| HC2 | 0.50 | 0.451 | falla |
| HC3 | 1.00 | 0.165 | falla |

**Interpretación de cada panel.**

- *Imagen*: el fantoma se detecta bien; 3 ROIs de bajo contraste verdes y 1 roja (LC3).
- *Bajo contraste*: LC3 tiene contraste 0.012 y visibilidad 68.6 < 100, por eso no se ve. Con el EPID, ese contraste necesitaría un objeto más grande o más dosis (Rose: C<sub>mín</sub> ∝ 1/(d·√dosis)).
- *rMTF*: cae muy rápido: ya a 0.5 lp/mm está por debajo de 0.5. **MTF50 = 0.47 lp/mm**, es decir, detalles de ≈ 1.1 mm, unas **3.5 veces peor** que el panel kV (1.63 lp/mm, ≈ 0.31 mm).

**Conclusión.** El resultado no indica un problema: es la física esperada de la imagen MV. Lo que se controla es que este 0.47 lp/mm **no cambie** con el tiempo.

![SNC MV-QA analizado (figura del fundamento)](07_snc_mv_analizada.png)

*Figura 7. SNC MV-QA analizado con etiquetas de ROIs.*

## 3.7 Estudio 4: Las Vegas (MV, EPID)

**Por qué se hace este estudio.** El Las Vegas es el fantoma clásico de **contraste-detalle** para imagen portal MV. Tiene agujeros de **cinco diámetros** y varias **profundidades**: la profundidad fija el contraste (C ≈ Δμ·t) y el diámetro fija el área. Así mide algo que los demás fantomas no miden: **cómo depende la detectabilidad del tamaño del objeto**, que es la predicción central del modelo de Rose ([2.5](#25-ruido-cuántico-y-detectabilidad-el-modelo-de-rose-a-fondo), [2.6](#26-contraste-detalle-la-física-del-fantoma-las-vegas)).

**Mi resultado:**

![Resultado Las Vegas](resultado_LasVegas.png)

| Métrica | Valor | Línea base | Tolerancia | Estado |
|---|---|---|---|---|
| ROIs de bajo contraste vistas | **12 de 20** | 12 | −1 | Dentro |
| Contraste mediano / CNR mediano | 0.01 / 7.6 | — | — | — |
| Alto contraste (MTF) | **No evaluable** | — | — | El fantoma no tiene barras |

Reporte completo: [`reporte_LasVegas.pdf`](reporte_LasVegas.pdf) (solo 2 páginas: no hay gráfica rMTF).

**Interpretación de cada panel.**

- *Imagen*: matriz de agujeros en cruz; los grandes (abajo y a la derecha) se ven en verde y los pequeños o poco profundos en rojo. Los 4 círculos azules son las ROIs de fondo.
- *Bajo contraste*: aquí el panel tiene **tres curvas**: contraste, CNR y **visibilidad** (estrellas), con la línea azul del umbral 100. La curva **no es monótona** (sube y baja en "dientes de sierra") porque las ROIs recorren cada tamaño de agujero: al pasar a un tamaño mayor el contraste y la visibilidad vuelven a subir. Todo el fantoma está por debajo de la línea de 0.05 (contraste máximo ≈ 0.044), y aun así se ven 12 ROIs: de nuevo, lo que decide es la visibilidad.
- *No hay panel rMTF*: el Las Vegas no tiene patrones periódicos de frecuencia conocida, así que no se puede construir una MTF. No es un fallo del script, que imprime "ALTO CONTRASTE: NO EVALUADO".

**Lectura física del contraste-detalle** (datos de la imagen demo, sección [2.6](#26-contraste-detalle-la-física-del-fantoma-las-vegas)): con agujeros de 12.7 mm basta un contraste de 0.003 para verse; con 3.2 mm hace falta ≈ 0.025; con 1.4 mm ningún agujero se ve. **Cuanto más pequeño el objeto, más contraste necesita**, tal como predice Rose (C<sub>mín</sub> ∝ 1/d).

![Las Vegas analizado (figura del fundamento)](08_las_vegas_analizada.png)

*Figura 8. Las Vegas analizado con etiquetas de ROIs.*

**Conclusión.** El EPID detecta 12 de 20 agujeros, igual que la línea base. Junto con el SNC MV-QA, completa el control del EPID: Las Vegas para bajo contraste y contraste-detalle, SNC MV-QA para resolución.

## 3.8 Los cuatro estudios comparados

| | Leeds TOR | SNC kV-QA | SNC MV-QA | Las Vegas |
|---|---|---|---|---|
| Clase pylinac | `LeedsTOR` | `SNCkV` | `SNCMV` | `LasVegas` |
| Haz | kV | kV | MV (EPID) | MV (EPID) |
| ROIs de bajo contraste | 18 (un tamaño) | 4 | 4 | 20 (cinco tamaños) |
| Grupos de barras (lp/mm) | 12: 0.5 a 1.8 | 0.6, 1.2, 1.8, 2.4 | 0.1, 0.2, 0.5, 1.0 | ninguno |
| Rango de contraste (Michelson) | 0.014 a 0.41 | 0.022 a 0.30 | 0.012 a 0.37 | 0.003 a 0.044 |
| Bajo contraste vistas | 10/18 | 4/4 | 3/4 | 12/20 |
| MTF50 (lp/mm) | 1.63 | 1.70 | 0.47 | no evaluable |
| PIU | 91.8 % | 98.7 % | 98.4 % | 98.4 % |

Ideas físicas que resume la tabla:

- Las **frecuencias de las barras están elegidas para cada modalidad**: el SNC MV-QA usa 0.1–1.0 lp/mm porque un EPID no resuelve mucho más; el SNC kV-QA llega a 2.4 lp/mm.
- El **SNC MV-QA** tiene una ROI de bajo contraste (LC3, C = 0.012) con $V = 68.6$ que no se ve: a ese contraste, el EPID necesitaría un objeto más grande o más dosis.
- El **Las Vegas** tiene los contrastes más bajos de todos porque está pensado para MV, donde $\Delta\mu$ es pequeño (sección 2.4.2). Su fortaleza es separar el efecto del **tamaño**, cosa que los otros (un solo tamaño de disco) no hacen.
- Para un control completo de un EPID: **Las Vegas** (contraste-detalle) + **SNC MV-QA** (resolución). Para el panel kV, el Leeds TOR o el SNC kV-QA solos ya cubren ambos aspectos.

---

# Parte 4. Control de calidad e interpretación

## 4.1 Línea base, tolerancias y TG-142

### 4.1.1 Qué dice TG-142

El informe AAPM TG-142 incluye, para imagen planar kV y MV, pruebas **mensuales** de resolución espacial, contraste y uniformidad/ruido, cuya tolerancia es **"línea base"**: el valor de referencia medido en la aceptación o puesta en marcha. No da un valor absoluto porque depende del equipo, del fantoma y del protocolo de adquisición. Lo que se controla es la **estabilidad en el tiempo**.

### 4.1.2 Cómo se mide una buena línea base

1. Equipo recién calibrado (campo oscuro, campo plano, mapa de píxeles defectuosos).
2. **Protocolo fijo**: mismas UM o mAs, energía, kVp, SID, tamaño de campo, posición del fantoma (centrado, sobre la camilla en el isocentro) y modo de adquisición. Sin filtros de procesado distintos.
3. Varias adquisiciones (por ejemplo 3 a 5) para estimar la **reproducibilidad** de cada métrica: media $\bar x$ y desviación estándar $s$.
4. Mismos parámetros de pylinac (umbrales, `roi_size_factor`, método de contraste).
5. Rehacer la línea base después de cada intervención que cambie el sistema (cambio de panel, recalibración mayor, cambio de software).

### 4.1.3 Cómo se elige una tolerancia

Una tolerancia tiene que ser **mayor que la variabilidad de la propia medida**, o el equipo "fallaría" por azar. Una regla habitual (gráfico de control de Shewhart) es:

$$
\text{límites} = \bar x \pm 3s \quad (\approx 99.7\ \% \text{ de las medidas si nada cambió})
$$

y por fuera de esos límites se investiga. Las tolerancias del script se justifican así:

| Métrica | Tolerancia del script | Por qué tiene esa forma |
|---|---|---|
| MTF50 | ±10 % relativa | Relativa porque la MTF50 varía de 0.47 (MV) a 1.7 (kV): un mismo porcentaje sirve para ambos. Bilateral porque un **aumento** también es sospechoso (por ejemplo, un filtro de realce activado). |
| ROIs vistas | −1 ROI | Unilateral (ver más es una mejora) y entera porque es un conteo. Se permite 1 porque una ROI cerca del umbral cambia de estado solo por el ruido (en el Las Vegas, la ROI de 12.7 mm con V = 105.9 está a un 6 % del umbral). |
| PIU | ±2 puntos | Absoluta. |

### 4.1.4 Lo que significa físicamente ±2 puntos de PIU

Usando la sección 2.8.2, $\sigma/\bar I = (100 - \text{PIU})/232.6$:

| Fantoma | PIU base | Ruido relativo base | PIU límite | Ruido relativo límite | Aumento de ruido | Dosis equivalente |
|---|---|---|---|---|---|---|
| Leeds TOR | 91.8 % | 0.035 | 89.8 % | 0.044 | ×1.24 | ≈ 65 % |
| SNC MV-QA | 98.4 % | 0.0069 | 96.4 % | 0.0155 | ×2.25 | ≈ 20 % |

(La dosis equivalente sale de $\sigma \propto 1/\sqrt{\text{dosis}}$: dosis $\propto 1/(\text{aumento})^2$.)

Es decir, la misma tolerancia de ±2 puntos es **estricta** en el Leeds (detecta una caída de dosis del 35 %) y **muy permisiva** en el SNC MV-QA (solo detecta si el ruido se duplica). Esto muestra por qué, con datos reales, cada tolerancia se debería ajustar a la reproducibilidad medida de cada fantoma ($\bar x \pm 3s$). *(Análisis propio a partir de los datos demo.)*

### 4.1.5 Veredicto global

El script declara **PASA** solo si **todas** las métricas de un fantoma están dentro de tolerancia (`all(...)`). Un fallo no implica que el equipo no se pueda usar: implica **investigar** (repetir la adquisición, revisar posición y protocolo, recalibrar) antes de concluir que el sistema se degradó.

## 4.2 Qué falla físicamente cuando cambia cada métrica

| Causa física | Bajo contraste vistas / CNR | MTF50 | PIU |
|---|---|---|---|
| Menos dosis (UM o mAs) o error de protocolo | Baja ($\propto\sqrt{\text{dosis}}$) | Casi igual (sube algo el suelo de ruido) | Baja |
| Calibración de campo plano antigua | Baja (ruido estructurado) | Casi igual | Baja |
| Píxeles o líneas muertas | Puede fallar una ROI | Puede fallar un grupo | Baja localmente |
| Daño por radiación del fósforo / panel envejecido | Baja (menos señal, más ruido relativo) | Puede bajar | Baja |
| Foco del linac o del tubo más grande | Casi igual | **Baja** | Igual |
| Error de distancia (SID, panel caído), fantoma mal colocado | Puede fallar la detección | Puede bajar | Igual |
| Filtro de suavizado activado | Puede subir (menos ruido) | **Baja** | Sube |
| Filtro de realce activado | Puede bajar (más ruido) | **Sube** | Baja |
| Cambio de energía o de kVp | Cambia el contraste de sujeto (sección 2.4) | Cambia | Cambia |

Este cuadro es el razonamiento que se espera en un examen: **cada métrica es sensible a un mecanismo físico distinto**, por eso se miden juntas.

## 4.3 Conclusiones

1. **Detección correcta del fantoma.** El contorno azul coincide con el fantoma y las ROIs caen sobre los discos y las barras, así que las mediciones son válidas.
2. **Bajo contraste.** El sistema permite ver **10 de 18 discos**. El último disco visto (LC9) tiene contraste ≈ 0.08; por debajo de ese contraste el ruido impide distinguir los discos con este tamaño de ROI.
3. **Resolución espacial.** **MTF50 = 1.63 lp/mm**, con 11 de 12 grupos de barras aprobados. La caída fuerte cerca de 1.8 lp/mm es coherente con el límite de muestreo del detector (Nyquist ≈ 1.9 lp/mm para un píxel de ≈ 0.26 mm).
4. **Uniformidad.** PIU = 91.8 %, señal razonablemente homogénea dentro de las ROIs.
5. **Uso en control de calidad.** Estos números por sí solos no "aprueban" ni "reprueban" el equipo: según TG-142, se registran como **línea base** en la aceptación y en cada control periódico se comparan con ella. Una disminución en el número de discos vistos, en el CNR o en la MTF50 indicaría **degradación del panel** (envejecimiento del centelleador, píxeles defectuosos, problemas de calibración de ganancia/offset) o cambios en la técnica de adquisición (kVp, mAs, filtración).

**En una frase:** el módulo *Planar Imaging* de pylinac permite verificar de forma objetiva y repetible que la calidad de imagen del panel kV/MV se mantiene dentro de tolerancia, sustituyendo la evaluación visual subjetiva por métricas físicas (contraste, CNR, visibilidad, rMTF y uniformidad).

**Conclusión de los cuatro estudios.** Con mi ejecución (pylinac 3.50.0) los cuatro fantomas reproducen la línea base: el panel kV resuelve ≈ 1.6–1.7 lp/mm y detecta 10/18 (Leeds) y 4/4 (SNC kV) objetos de bajo contraste; el EPID MV resuelve 0.47 lp/mm y detecta 3/4 (SNC MV) y 12/20 (Las Vegas). Las diferencias entre kV y MV no son fallos sino la física esperada: menor contraste de sujeto por el dominio del efecto Compton, menor eficiencia cuántica y mayor emborronamiento del EPID. El control de calidad consiste en que estos números **se mantengan** dentro de tolerancia en el tiempo.

---

# Parte 5. Preparación del examen

## 5.1 Preguntas de repaso

### 5.1.1 Conceptos básicos y Leeds TOR

**¿Cuál es la finalidad del código?**
Realizar el control de calidad de imagen de un sistema de imagen planar (kV o EPID MV) analizando automáticamente la imagen de un fantoma, y obtener métricas de bajo contraste, resolución espacial y uniformidad comparables en el tiempo.

**¿Qué diferencia hay entre contraste y CNR?**
El contraste es la diferencia relativa de señal entre objeto y fondo; el CNR divide ese contraste por el ruido. Dos imágenes con el mismo contraste pueden tener distinta detectabilidad si una es más ruidosa.

**¿Por qué LC10 sale en rojo si su contraste (0.057) es mayor que 0.05?**
Porque en pylinac 3.x el criterio de "visto" es la **visibilidad de Rose** ($V = C\sqrt{A}/\sigma$), con umbral 100, y LC10 tiene $V = 67.6$.

**¿Qué es la MTF y qué significa MTF50 = 1.63 lp/mm?**
La MTF describe qué fracción de la modulación del objeto se transfiere a la imagen en función de la frecuencia espacial. MTF50 = 1.63 lp/mm significa que a esa frecuencia el sistema conserva el 50 % de la modulación que conserva para barras gruesas.

**¿Por qué la rMTF del primer grupo vale exactamente 1?**
Porque es una MTF *relativa*: todas las modulaciones se normalizan a la del grupo de menor frecuencia (0.5 lp/mm).

**¿Por qué las imágenes MV tienen menos contraste que las kV?**
Porque a energías de MV domina el efecto Compton, que depende de la densidad electrónica y no del número atómico; en kV contribuye el efecto fotoeléctrico ($\propto Z^3$), que aumenta mucho las diferencias entre materiales.

**¿Qué limita la resolución de un panel plano?**
El tamaño del píxel (frecuencia de Nyquist), la dispersión de la luz en el centelleador, el tamaño del punto focal y la dispersión del haz.

**¿Qué pasa si las ROIs salen desplazadas o giradas?**
La detección del fantoma falló o la imagen está invertida: se prueba `invert=True`, se verifica que el fantoma esté centrado y no toque los bordes de la imagen, y se da la SSD correcta en milímetros.

**¿Por qué con el fantoma Las Vegas no sale alto contraste?**
Porque el Las Vegas solo tiene agujeros de contraste-detalle y no tiene pares de líneas; pylinac no define ROIs de alto contraste para él y no calcula rMTF. El alto contraste se evalúa con otro fantoma, por ejemplo el SNC MV-QA (`SNCMV`).

**¿Cómo se analiza otro fantoma?**
Cambiando la clase (`Fantoma = StandardImagingQC3`, `LasVegas`, etc.); los métodos `analyze()`, `results()`, `plot_analyzed_image()` y `publish_pdf()` son los mismos.

### 5.1.2 Imagen MV, Rose, MTF y línea base

**¿Por qué un agujero de 1 mm en aluminio tiene unas 6 veces menos contraste en MV que en kV?**
Porque $C \approx \Delta\mu\,t$ y $\mu$ del aluminio pasa de 0.75 cm⁻¹ (60 keV) a 0.12 cm⁻¹ (≈ 2 MeV). En MV domina el efecto Compton, que depende de la densidad electrónica y no del número atómico.

**¿Para qué sirve la placa de cobre de un EPID?**
Convierte los fotones de MV en electrones secundarios que depositan energía en el fósforo (capa de acumulación) y filtra la radiación dispersa de baja energía. A cambio, el alcance de esos electrones empeora la resolución.

**Si se duplica la dosis, ¿cuánto cambia el CNR?**
Aumenta en un factor $\sqrt 2 \approx 1.41$, porque el ruido cuántico es poissoniano.

**¿Qué es la SNR de Rose y cuánto vale el umbral clásico?**
$k = C\sqrt{\Phi A}$: el exceso de fotones del objeto dividido por el ruido del fondo en la misma área. Un observador humano detecta el objeto cuando $k \gtrsim 5$.

**¿Por qué pylinac usa un umbral de 100 y no 5?**
Porque su visibilidad usa contraste de Michelson, la desviación estándar por píxel de la imagen normalizada y un ruido real correlacionado; el valor 100 es un umbral práctico, no una constante física. Lo importante es mantenerlo fijo entre la línea base y los controles.

**¿Qué es un diagrama contraste-detalle y qué forma tiene la curva umbral?**
Es el contraste mínimo visible en función del tamaño del objeto. Según Rose, $C_{\min}\cdot d = \text{cte}$: en escala log-log es una recta de pendiente −1. Se curva hacia arriba en tamaños pequeños por la MTF.

**¿Por qué el Las Vegas no tiene resultado de alto contraste?**
Porque no tiene un patrón periódico de frecuencia conocida (pares de líneas); sin eso no se puede construir la rMTF.

**¿Por qué la MTF del sistema es un producto?**
Porque la imagen es la convolución del objeto con las PSF de cada etapa, y en el dominio de frecuencias la convolución se convierte en producto.

**¿Qué es la frecuencia de Nyquist y por qué es sospechosa la MTF30 de 2.32 lp/mm del SNC kV?**
$f_N = 1/(2a)$ es la frecuencia máxima que el muestreo puede representar. Con un píxel de 0.259 mm, $f_N = 1.93$ lp/mm; el grupo de 2.4 lp/mm está por encima y se registra con aliasing, así que esa MTF30 no indica resolución real.

**¿Por qué el ruido puede hacer que la rMTF parezca mejor?**
Porque el método pico-valle usa el máximo y el mínimo absolutos de la ROI; el ruido los separa unos $6\sigma$ aunque no haya barras, y eso infla la modulación de los grupos finos.

**¿Qué está midiendo realmente la PIU de pylinac?**
Sobre todo el ruido relativo dentro de cada ROI: $\text{PIU} \approx 100(1 - 2.326\,\sigma/\bar I)$. Para gradientes a gran escala habría que analizar un campo abierto.

**¿Por qué la tolerancia de MTF50 es relativa y bilateral?**
Relativa para que valga igual para kV y MV; bilateral porque un aumento puede indicar un filtro de realce o un cambio de procesado, que también invalida la comparación.

**¿Por qué no se pueden comparar los resultados del Leeds con los del Las Vegas?**
Porque son modalidades distintas (kV y MV), con contrastes de sujeto distintos, detectores distintos y diseños de fantoma distintos. Cada fantoma se compara solo con su propia línea base.

---

# Parte 6. Anexos

## 6.1 Archivos del repositorio

Todo está en la carpeta principal (sin subcarpetas) para que las imágenes se vean bien en GitHub.

| Archivo | Para qué sirve |
|---|---|
| `README.md` | Este documento: ejecución, fundamento físico, explicación de cada estudio, imagen y reporte, y resultados |
| `requirements.txt` | Librerías necesarias; se instalan con `py -3.12 -m pip install -r requirements.txt` |
| `planar_phantom_v2.py` | **Script principal del examen.** Analiza Leeds TOR, SNC kV, SNC MV y Las Vegas y compara con la línea base. Solo se edita la sección `CONFIGURACION` |
| `planar_phantom.py` | Primera versión: solo el Leeds TOR. Se conserva como referencia |
| `fundamento_teorico.md` | Documento teórico original de la versión 1 (su contenido está integrado en este README) |
| `fundamento_teorico_v2.md` | Documento teórico original de la versión 2 (su contenido está integrado en este README) |
| `generar_figuras.py`, `generar_figuras_v2.py` | Regeneran las figuras 01–06 y 09–13 |
| `resultado_LeedsTOR.png`, `resultado_SNCkV.png`, `resultado_SNCMV.png`, `resultado_LasVegas.png` | **Mis resultados**: imagen analizada de cada fantoma ([Parte 3](#parte-3-por-qué-cada-estudio-y-qué-significa-cada-resultado)) |
| `reporte_LeedsTOR.pdf`, `reporte_SNCkV.pdf`, `reporte_SNCMV.pdf`, `reporte_LasVegas.pdf` | **Mis resultados**: reporte PDF de pylinac de cada fantoma ([3.3](#33-cómo-leer-cualquier-reporte-pdf)) |
| `01_imagen_cruda.png` … `06_visibilidad_rose.png` | Figuras del estudio Leeds TOR ([3.4](#34-estudio-1-leeds-tor-kv)) |
| `07_snc_mv_analizada.png`, `08_las_vegas_analizada.png` | Figuras de los estudios MV ([3.6](#36-estudio-3-snc-mv-qa-mv-epid), [3.7](#37-estudio-4-las-vegas-mv-epid)) |
| `09_…` a `13_….png` | Figuras de la física a fondo: contraste-detalle, simulación de Rose, rMTF y Nyquist, pico-valle, PIU frente a ruido |
| `captura_figura1…5_*.png` | Capturas de la ejecución de la versión 1 en mi computadora ([6.2](#62-capturas-de-la-ejecución-de-la-versión-1)) |

**Cómo subirlo a GitHub a mano:** crear un repositorio nuevo en github.com (botón **New**), entrar en **Add file → Upload files**, arrastrar **todos los archivos** de la carpeta (no la carpeta entera, para que queden en la raíz) y pulsar **Commit changes**. GitHub muestra este README como portada.

## 6.2 Capturas de la ejecución de la versión 1

Ejecución de `planar_phantom.py` en Windows con VS Code y pylinac 3.48.0. Los resultados son idénticos a los de las figuras del documento.

**Imagen analizada (ventana "Figure 2")**

![Captura imagen analizada](captura_figura2_imagen.png)

**Bajo contraste (ventana "Figure 4")**

![Captura bajo contraste](captura_figura4_bajo_contraste.png)

**rMTF (ventana "Figure 3")**

![Captura rMTF](captura_figura3_rmtf.png)

**Resumen (ventana "Figure 1")**

![Captura resumen](captura_figura1_resumen.png)

**Resumen con etiquetas de ROIs (ventana "Figure 5")**

![Captura resumen con etiquetas](captura_figura5_resumen_etiquetas.png)

## 6.3 Referencias

1. Kerns, J. *pylinac: Planar Imaging module documentation.* https://pylinac.readthedocs.io/en/latest/planar_imaging.html
2. Klein, E. E. et al. (2009). *Task Group 142 report: Quality assurance of medical accelerators.* Medical Physics, 36(9), 4197–4212.
3. Herman, M. G. et al. (2001). *Clinical use of electronic portal imaging: Report of AAPM Radiation Therapy Committee Task Group 58.* Medical Physics, 28(5), 712–737.
4. Rose, A. (1948). *The sensitivity performance of the human eye on an absolute scale.* Journal of the Optical Society of America, 38(2), 196–208.
5. Bushberg, J. T., Seibert, J. A., Leidholdt, E. M., Boone, J. M. *The Essential Physics of Medical Imaging.* Lippincott Williams & Wilkins (capítulos de contraste, ruido y MTF).
6. Leeds Test Objects Ltd. *TOR 18FG test object.* https://www.leedstestobjects.com

**Referencias de física a fondo:**

1. Rose, A. (1948). *The sensitivity performance of the human eye on an absolute scale.* J. Opt. Soc. Am. 38(2), 196–208.
2. Burgess, A. E. (1999). *The Rose model, revisited.* J. Opt. Soc. Am. A 16(3), 633–646.
3. Coltman, J. W. (1954). *The specification of imaging properties by response to a sine wave input.* J. Opt. Soc. Am. 44(6), 468–471.
4. Antonuk, L. E. (2002). *Electronic portal imaging devices: a review and historical perspective of contemporary technologies and research.* Phys. Med. Biol. 47(6), R31–R65.
5. Hubbell, J. H., Seltzer, S. M. *Tables of X-Ray Mass Attenuation Coefficients and Mass Energy-Absorption Coefficients.* NIST Standard Reference Database 126. https://www.nist.gov/pml/x-ray-mass-attenuation-coefficients
6. Klein, E. E. et al. (2009). *Task Group 142 report: Quality assurance of medical accelerators.* Med. Phys. 36(9), 4197–4212.
7. Código fuente de pylinac 3.48.0: `pylinac/planar_imaging.py` (clases `LasVegas`, `SNCkV`, `SNCMV`), `pylinac/core/contrast.py` (visibilidad) y `pylinac/core/mtf.py` (rMTF). https://github.com/jrkerns/pylinac
