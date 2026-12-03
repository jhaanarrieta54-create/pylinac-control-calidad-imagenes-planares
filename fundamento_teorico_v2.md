# Fundamento teórico de la versión 2

**Física que hay detrás de `planar_phantom_v2.py`: imagen MV, detectabilidad (Rose y contraste-detalle), resolución espacial (MTF), uniformidad y control con línea base**

Este documento **complementa** al [fundamento teórico principal](fundamento_teorico.md). Allí están las definiciones básicas (Beer-Lambert, contraste de Michelson, CNR, la fórmula de visibilidad, la rMTF, la PIU y el algoritmo de pylinac). Aquí no se repiten: se profundiza en la física que necesitas para entender **por qué** la versión 2 mide lo que mide y **cómo interpretar** sus números.

Todos los valores numéricos salen de ejecutar **pylinac 3.48.0** sobre las imágenes demo de los cuatro fantomas, con los mismos umbrales del script (0.05, 0.5 y visibilidad 100). Las figuras 09, 11 y 13 usan esos datos reales; las figuras 10 y 12 son simulaciones didácticas. Todas se regeneran con [`generar_figuras_v2.py`](generar_figuras_v2.py).

---

## Índice

1. [Qué pregunta física responde cada parte del script](#1-qué-pregunta-física-responde-cada-parte-del-script)
2. [Física de la imagen MV y del EPID](#2-física-de-la-imagen-mv-y-del-epid)
3. [Ruido cuántico y detectabilidad: el modelo de Rose a fondo](#3-ruido-cuántico-y-detectabilidad-el-modelo-de-rose-a-fondo)
4. [Contraste-detalle: la física del fantoma Las Vegas](#4-contraste-detalle-la-física-del-fantoma-las-vegas)
5. [Alto contraste: la MTF a fondo](#5-alto-contraste-la-mtf-a-fondo)
6. [Uniformidad: qué mide realmente la PIU](#6-uniformidad-qué-mide-realmente-la-piu)
7. [Los cuatro fantomas comparados](#7-los-cuatro-fantomas-comparados)
8. [Línea base, tolerancias y control de calidad](#8-línea-base-tolerancias-y-control-de-calidad)
9. [Qué falla físicamente cuando cambia cada métrica](#9-qué-falla-físicamente-cuando-cambia-cada-métrica)
10. [Preguntas de repaso de la versión 2](#10-preguntas-de-repaso-de-la-versión-2)
11. [Referencias adicionales](#11-referencias-adicionales)

---

## 1. Qué pregunta física responde cada parte del script

| Parte del script v2 | Pregunta física | Sección |
|---|---|---|
| Lista `ANALISIS` con kV y MV | ¿Por qué un mismo detector/fantoma da resultados tan distintos en kV y en MV? | 2 |
| `UMBRAL_VISIBILIDAD = 100` y tabla de bajo contraste | ¿Cuándo un objeto de poco contraste "se ve" a pesar del ruido? | 3 |
| Las Vegas (solo bajo contraste) | ¿Cómo depende la detectabilidad del tamaño del objeto? | 4 |
| `reporte_alto_contraste()` con rMTF 80/50/30 | ¿Qué detalle más pequeño se transfiere a la imagen y qué lo limita? | 5 |
| `mtf_seguro()` | ¿Por qué no se debe extrapolar la rMTF? | 5.6 |
| PIU en la línea base | ¿Qué está midiendo realmente la uniformidad? | 6 |
| `LINEA_BASE` y tolerancias | ¿Cómo se decide si un cambio es real o es ruido de la medida? | 8 |

---

## 2. Física de la imagen MV y del EPID

### 2.1 Contraste de sujeto: de Beer-Lambert a una fórmula útil

Considera un objeto de espesor $t$ con coeficiente $\mu_o$ dentro de un fondo de coeficiente $\mu_f$ (por ejemplo, un agujero de profundidad $t$ en una placa: el "objeto" es aire, $\mu_o \approx 0$). Las intensidades transmitidas detrás del fondo y detrás del objeto son:

$$
I_f = I_0\,e^{-\mu_f L}, \qquad I_o = I_0\,e^{-\mu_f (L-t) - \mu_o t}
$$

El **contraste de sujeto** (Weber) es:

$$
C_s = \frac{I_o - I_f}{I_f} = e^{(\mu_f-\mu_o)\,t} - 1 \;\approx\; \Delta\mu \cdot t \qquad (\text{si } \Delta\mu\,t \ll 1)
$$

**Conclusión clave:** para objetos de poco contraste, el contraste es proporcional a la **diferencia de coeficientes de atenuación** y al **espesor**. Toda la diferencia entre kV y MV está en $\Delta\mu$.

### 2.2 Por qué en MV el contraste es mucho menor (ejemplo numérico)

Coeficientes másicos del aluminio (tablas NIST de Hubbell y Seltzer, densidad 2.70 g/cm³):

| Energía | $\mu/\rho$ (cm²/g) | $\mu$ (cm⁻¹) | Contraste de un agujero de 1 mm |
|---|---|---|---|
| 60 keV (energía típica de un haz kV) | 0.278 | 0.750 | $\approx 0.075 \Rightarrow$ **7.5 %** |
| 2 MeV (energía media aproximada de un haz de 6 MV) | 0.0432 | 0.117 | $\approx 0.012 \Rightarrow$ **1.2 %** |

El mismo detalle tiene unas **6 veces menos contraste en MV**. El motivo físico:

- A 60 keV todavía contribuye el **efecto fotoeléctrico**, cuya sección eficaz crece como $Z^{3\text{–}4}/E^3$: separa mucho materiales de distinto número atómico.
- A 1–2 MeV domina casi por completo el **efecto Compton**, cuya probabilidad por electrón es casi independiente de $Z$. Entonces $\mu \propto \rho_e$ (densidad electrónica) y los materiales solo se diferencian por su densidad. La **producción de pares** ($\propto Z^2$) empieza por encima de 1.022 MeV pero en un haz de 6 MV es una contribución pequeña.

Por eso el fantoma MV (Las Vegas) tiene contrastes de 0.3 % a 4 % (ver sección 4), mientras que el Leeds TOR kV llega al 41 %. **No se pueden comparar los números de bajo contraste entre kV y MV**: cada modalidad necesita su propia línea base.

### 2.3 El efecto de la radiación dispersa

Parte de los fotones que llegan al detector fueron dispersados en el fantoma. Si $S$ es la señal dispersa y $P$ la primaria, la dispersión añade una señal casi uniforme que **reduce el contraste**:

$$
C = \frac{C_s}{1 + \text{SPR}}, \qquad \text{SPR} = \frac{S}{P}
$$

En imagen portal la gran distancia entre fantoma y panel (el panel está a ≈ 150 cm de la fuente y el fantoma a ≈ 100 cm) reduce la fracción de dispersión que alcanza el detector (efecto de **separación de aire**), pero no la elimina.

### 2.4 Cómo está construido un EPID y qué lo limita

Un EPID de silicio amorfo (el que mide el fantoma Las Vegas y el SNC MV-QA) tiene, de arriba abajo:

1. **Placa metálica de ≈ 1 mm de cobre.** Los fotones de MV casi no interaccionan en un fósforo delgado; la placa los convierte en **electrones secundarios** (por Compton) que luego depositan energía en el fósforo. Actúa como capa de **acumulación (build-up)** y además filtra la dispersión de baja energía.
2. **Pantalla de fósforo de Gd₂O₂S:Tb**, que convierte la energía de los electrones en luz visible.
3. **Matriz de fotodiodos y TFT de a-Si**, que convierte la luz en carga píxel a píxel.

Consecuencias físicas:

- **Eficiencia cuántica muy baja** (del orden de unos pocos por ciento en MV, frente al 50–80 % de un panel kV de CsI). La mayoría de los fotones atraviesan el detector sin ser registrados. El número de fotones efectivamente detectados es el "**sumidero cuántico**" que fija el ruido (sección 3), y por eso las imágenes MV necesitan más dosis para un CNR aceptable.
- **Peor resolución**: los electrones secundarios recorren milímetros en el cobre y el fósforo antes de frenarse, y la luz se dispersa lateralmente en el fósforo. Ambos efectos ensanchan la PSF.
- El **foco del acelerador** (la mancha donde los electrones golpean el blanco) mide del orden de 1–2 mm, mucho más que el foco de un tubo de rayos X kV (≈ 0.4–1.2 mm). Esto añade penumbra geométrica (sección 5.3).

El panel kV, en cambio, usa **CsI:Tl en columnas**: los cristales en forma de aguja guían la luz hacia el fotodiodo (como fibras ópticas) y dispersan mucho menos. Eso, junto con el foco pequeño, explica que la MTF50 kV (≈ 1.6–1.7 lp/mm) sea **más de tres veces** la MTF50 MV (0.47 lp/mm) en las imágenes demo.

---

## 3. Ruido cuántico y detectabilidad: el modelo de Rose a fondo

### 3.1 Estadística de Poisson

Si en un área $A$ se detectan en promedio $N = \Phi A$ fotones ($\Phi$ = fluencia de fotones detectados por unidad de área), el número fluctúa según Poisson:

$$
\sigma_N = \sqrt{N}, \qquad \text{SNR} = \frac{N}{\sigma_N} = \sqrt{N}
$$

Como $N$ es proporcional a la dosis (UM en el linac, mAs en kV):

$$
\text{SNR} \propto \sqrt{\text{dosis}}, \qquad \text{CNR} \propto \sqrt{\text{dosis}}
$$

**Para duplicar el CNR hay que cuadruplicar la dosis.** Esto explica por qué una línea base solo vale si la adquisición se repite siempre con las mismas UM o mAs.

### 3.2 Derivación del criterio de Rose

Un disco de área $A$ con contraste $C$ produce un exceso de cuentas $\Delta N = C\,\Phi A$ respecto al fondo. El ruido del fondo en esa misma área es $\sqrt{\Phi A}$. El cociente es la **SNR de Rose**:

$$
k = \frac{\Delta N}{\sigma} = \frac{C\,\Phi A}{\sqrt{\Phi A}} = C\sqrt{\Phi A}
$$

Rose (1948) encontró que un observador humano detecta el objeto con seguridad cuando $k \gtrsim 5$ (valores entre 3 y 5 según el autor). Tres consecuencias directas:

1. **Tamaño**: $k \propto \sqrt{A} \propto d$. Un disco el doble de grande se ve con la mitad de contraste.
2. **Dosis**: $k \propto \sqrt{\Phi}$. Más dosis permite ver contrastes menores.
3. **Contraste umbral**: $C_{\min} = \dfrac{k}{d\sqrt{\pi\Phi/4}}$, es decir, $C_{\min}\cdot d = \text{constante}$. Esta es la **recta de Rose** del diagrama contraste-detalle (sección 4).

![Simulación del criterio de Rose](10_simulacion_rose.png)

*Figura 10. Simulación (no es una imagen de pylinac): mismo ruido en los nueve paneles, contraste decreciente hacia abajo y tamaño creciente hacia la derecha. Los discos con SNR de Rose ≈ 4 prácticamente desaparecen; con SNR ≥ 16 se ven sin dudar. Observa que la diagonal (C = 0.06 con r = 3, C = 0.03 con r = 6, C = 0.015 con r = 12) tiene la misma SNR y una detectabilidad parecida.*

### 3.3 La visibilidad de pylinac frente a la SNR de Rose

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

---

## 4. Contraste-detalle: la física del fantoma Las Vegas

### 4.1 Diseño del fantoma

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

### 4.2 El diagrama contraste-detalle

![Diagrama contraste-detalle del Las Vegas](09_contraste_detalle_lasvegas.png)

*Figura 9. Contraste de cada ROI del Las Vegas demo frente a su diámetro, en escala log-log. Puntos azules: vistas; cruces naranjas: no vistas. La línea discontinua es $V = 100$ con el ruido mediano de las ROIs: $C = 100\,\sigma/(\sqrt{\pi}\,r)$.*

En escala log-log la curva umbral es una **recta de pendiente −1**, porque $C_{\min} \propto 1/d$ (sección 3.2). Las ROIs por encima de la recta se ven y las de abajo no. Las pocas que no cumplen exactamente la recta lo hacen porque cada ROI tiene su propio ruido (la recta usa el mediano).

En los objetos más pequeños (1.4 mm) aparece además un efecto que Rose no incluye: **el emborronamiento** (MTF finita) reduce el contraste medido de los detalles cercanos al límite de resolución. Por eso, en un diagrama contraste-detalle real, la curva umbral se curva hacia arriba para tamaños pequeños.

### 4.3 Por qué el Las Vegas no mide alto contraste

El alto contraste requiere un **patrón periódico de frecuencia conocida** (pares de líneas) para poder construir la rMTF en función de la frecuencia. Los agujeros del Las Vegas son objetos aislados, no periódicos: su visibilidad mezcla contraste, ruido y resolución en un solo número. Por eso pylinac no define ROIs de alto contraste para esta clase y el script imprime "NO EVALUADO". El EPID se completa con el **SNC MV-QA**, que sí tiene pares de líneas.

---

## 5. Alto contraste: la MTF a fondo

### 5.1 La MTF de un sistema es el producto de las MTF de sus etapas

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

### 5.2 Muestreo: apertura del píxel, Nyquist y aliasing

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

### 5.3 Geometría: magnificación y penumbra del foco

Con fuente a distancia $SID$ del detector y objeto a $SOD$ (distancia fuente-objeto), la magnificación es $M = SID/SOD$. Un foco de tamaño $F$ produce una penumbra en el detector:

$$
U_{\text{detector}} = F\,(M - 1), \qquad U_{\text{objeto}} = \frac{F\,(M-1)}{M}
$$

Ejemplo MV: $SOD = 100$ cm, $SID = 150$ cm, $M = 1.5$; con $F = 2$ mm, la penumbra referida al plano del objeto es $2 \times 0.5 / 1.5 \approx 0.67$ mm, del orden del tamaño de una barra a 0.75 lp/mm. Solo con esto ya se explica gran parte de la MTF50 MV ≈ 0.47 lp/mm.

Las frecuencias del fantoma (lp/mm) están definidas **en el plano del fantoma**. En pylinac son etiquetas nominales de cada clase; el parámetro `ssd` no cambia la rMTF, pero sí la escala con la que pylinac busca el fantoma: si el fantoma no está a la distancia supuesta, la detección o la colocación de las ROIs puede fallar. Con `ssd="auto"` pylinac prueba primero en el isocentro (SAD) y, si no encuentra el fantoma, a 5 cm del panel (SID − 50 mm).

### 5.4 Barras (onda cuadrada) frente a MTF verdadera (onda senoidal)

La MTF se define con objetos **senoidales**. Los fantomas usan **barras** (onda cuadrada), que contienen la frecuencia fundamental $f$ y armónicos impares $3f, 5f, \dots$ Lo que se mide con barras es la **función de transferencia de contraste (CTF)**, relacionada con la MTF por la serie de Coltman (1954):

$$
\text{CTF}(f) = \frac{4}{\pi}\left[\text{MTF}(f) - \frac{\text{MTF}(3f)}{3} + \frac{\text{MTF}(5f)}{5} - \cdots\right]
$$

Como los armónicos altos se atenúan mucho, a frecuencias medias y altas $\text{CTF} \approx \frac{4}{\pi}\text{MTF}$. Al dividir por el grupo de menor frecuencia, ese factor casi se cancela; por eso la rMTF es útil para **comparar en el tiempo**, aunque no es la MTF absoluta que se mediría con un borde o una rendija.

### 5.5 Cómo mide pylinac la modulación: el método pico-valle

Para cada grupo de barras pylinac toma el **máximo y el mínimo absolutos** de los píxeles de la ROI y calcula Michelson (código `pylinac/core/mtf.py`):

$$
M(f) = \frac{\max - \min}{\max + \min}, \qquad \text{rMTF}(f) = \frac{M(f)}{M(f_1)}
$$

![Método pico-valle](12_pico_valle.png)

*Figura 12. Simulación: un patrón de barras emborronado y con ruido. Las líneas naranjas son el máximo y el mínimo que usaría el método pico-valle. A frecuencia alta la modulación cae (0.68 → 0.42).*

Dos consecuencias físicas importantes:

- **El ruido sesga la rMTF hacia arriba.** El máximo de muchos píxeles con ruido gaussiano está unos $3\sigma$ por encima de la media, y el mínimo unos $3\sigma$ por debajo. Aunque las barras estuvieran completamente borradas, se mediría una modulación "de suelo" de aproximadamente $M_{\text{ruido}} \approx 6\sigma/(2\bar I)$. Con el ruido del Leeds demo ($\sigma \approx 0.01$, $\bar I \approx 0.35$), eso da $M \approx 0.09$, es decir, **una rMTF de ≈ 0.1 puede ser solo ruido**. Por eso valores de rMTF muy bajos no se interpretan.
- **Las imágenes más ruidosas parecen "más nítidas"** en los grupos finos. Si una línea base se mide con más dosis que el control mensual, la comparación de los grupos finos queda sesgada.

### 5.6 MTF80, MTF50 y MTF30: interpolación y significado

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

---

## 6. Uniformidad: qué mide realmente la PIU

### 6.1 Fuentes físicas de no uniformidad

- **Efecto talón** (kV): el ánodo inclinado absorbe más radiación del lado del ánodo, y la intensidad varía a lo largo del eje ánodo-cátodo.
- **Perfil del haz** (MV): "cuernos" del filtro aplanador, o perfil en pico en haces FFF.
- **Respuesta del panel**: cada píxel tiene distinta ganancia y distinta corriente oscura. Se corrige con la **calibración de campo oscuro (offset) y campo plano (ganancia)** y con el mapa de píxeles defectuosos. Si esta calibración envejece, aparece ruido estructurado.
- **Retardo y "ghosting"**: carga atrapada de una imagen anterior que deja un fantasma en la siguiente.

### 6.2 La PIU de pylinac es, en la práctica, una medida de ruido

Pylinac calcula la PIU **dentro de cada ROI pequeña** de bajo contraste, con los percentiles 1 y 99. Dentro de una ROI pequeña la señal de fondo es casi constante, así que lo que separa el percentil 1 del 99 es sobre todo el **ruido**. Para ruido gaussiano, $p_{99} - p_{1} \approx 2 \times 2.326\,\sigma$, y entonces:

$$
\text{PIU} = 100\left(1 - \frac{p_{99}-p_1}{p_{99}+p_1}\right) \approx 100\left(1 - 2.326\,\frac{\sigma}{\bar I}\right)
$$

![PIU frente a ruido](13_piu_vs_ruido.png)

*Figura 13. PIU de cada ROI calculada por pylinac frente a la que predice la fórmula anterior usando solo el ruido relativo $\sigma/\bar I$. Los puntos de los cuatro fantomas caen sobre la diagonal.*

Con los datos reales la coincidencia es casi exacta (peor ROI del Leeds: medida 91.8 %, predicha 91.7 %; SNC kV: 98.7 y 98.7; SNC MV: 98.4 y 98.4). **Conclusión:** la PIU de pylinac informa sobre el **ruido relativo**, no sobre gradientes a gran escala como el efecto talón. El Leeds sale con peor PIU (91.8 %) simplemente porque su imagen demo es más ruidosa ($\sigma \approx 0.010$ frente a ≈ 0.0025 en las SNC), no porque el campo sea menos homogéneo. Para evaluar la uniformidad a gran escala haría falta una imagen de campo abierto (sin fantoma) con ROIs repartidas por todo el campo.

---

## 7. Los cuatro fantomas comparados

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
- El **Las Vegas** tiene los contrastes más bajos de todos porque está pensado para MV, donde $\Delta\mu$ es pequeño (sección 2.2). Su fortaleza es separar el efecto del **tamaño**, cosa que los otros (un solo tamaño de disco) no hacen.
- Para un control completo de un EPID: **Las Vegas** (contraste-detalle) + **SNC MV-QA** (resolución). Para el panel kV, el Leeds TOR o el SNC kV-QA solos ya cubren ambos aspectos.

---

## 8. Línea base, tolerancias y control de calidad

### 8.1 Qué dice TG-142

El informe AAPM TG-142 incluye, para imagen planar kV y MV, pruebas **mensuales** de resolución espacial, contraste y uniformidad/ruido, cuya tolerancia es **"línea base"**: el valor de referencia medido en la aceptación o puesta en marcha. No da un valor absoluto porque depende del equipo, del fantoma y del protocolo de adquisición. Lo que se controla es la **estabilidad en el tiempo**.

### 8.2 Cómo se mide una buena línea base

1. Equipo recién calibrado (campo oscuro, campo plano, mapa de píxeles defectuosos).
2. **Protocolo fijo**: mismas UM o mAs, energía, kVp, SID, tamaño de campo, posición del fantoma (centrado, sobre la camilla en el isocentro) y modo de adquisición. Sin filtros de procesado distintos.
3. Varias adquisiciones (por ejemplo 3 a 5) para estimar la **reproducibilidad** de cada métrica: media $\bar x$ y desviación estándar $s$.
4. Mismos parámetros de pylinac (umbrales, `roi_size_factor`, método de contraste).
5. Rehacer la línea base después de cada intervención que cambie el sistema (cambio de panel, recalibración mayor, cambio de software).

### 8.3 Cómo se elige una tolerancia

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

### 8.4 Lo que significa físicamente ±2 puntos de PIU

Usando la sección 6.2, $\sigma/\bar I = (100 - \text{PIU})/232.6$:

| Fantoma | PIU base | Ruido relativo base | PIU límite | Ruido relativo límite | Aumento de ruido | Dosis equivalente |
|---|---|---|---|---|---|---|
| Leeds TOR | 91.8 % | 0.035 | 89.8 % | 0.044 | ×1.24 | ≈ 65 % |
| SNC MV-QA | 98.4 % | 0.0069 | 96.4 % | 0.0155 | ×2.25 | ≈ 20 % |

(La dosis equivalente sale de $\sigma \propto 1/\sqrt{\text{dosis}}$: dosis $\propto 1/(\text{aumento})^2$.)

Es decir, la misma tolerancia de ±2 puntos es **estricta** en el Leeds (detecta una caída de dosis del 35 %) y **muy permisiva** en el SNC MV-QA (solo detecta si el ruido se duplica). Esto muestra por qué, con datos reales, cada tolerancia se debería ajustar a la reproducibilidad medida de cada fantoma ($\bar x \pm 3s$). *(Análisis propio a partir de los datos demo.)*

### 8.5 Veredicto global

El script declara **PASA** solo si **todas** las métricas de un fantoma están dentro de tolerancia (`all(...)`). Un fallo no implica que el equipo no se pueda usar: implica **investigar** (repetir la adquisición, revisar posición y protocolo, recalibrar) antes de concluir que el sistema se degradó.

---

## 9. Qué falla físicamente cuando cambia cada métrica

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
| Cambio de energía o de kVp | Cambia el contraste de sujeto (sección 2) | Cambia | Cambia |

Este cuadro es el razonamiento que se espera en un examen: **cada métrica es sensible a un mecanismo físico distinto**, por eso se miden juntas.

---

## 10. Preguntas de repaso de la versión 2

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

## 11. Referencias adicionales

Además de las del fundamento teórico principal:

1. Rose, A. (1948). *The sensitivity performance of the human eye on an absolute scale.* J. Opt. Soc. Am. 38(2), 196–208.
2. Burgess, A. E. (1999). *The Rose model, revisited.* J. Opt. Soc. Am. A 16(3), 633–646.
3. Coltman, J. W. (1954). *The specification of imaging properties by response to a sine wave input.* J. Opt. Soc. Am. 44(6), 468–471.
4. Antonuk, L. E. (2002). *Electronic portal imaging devices: a review and historical perspective of contemporary technologies and research.* Phys. Med. Biol. 47(6), R31–R65.
5. Hubbell, J. H., Seltzer, S. M. *Tables of X-Ray Mass Attenuation Coefficients and Mass Energy-Absorption Coefficients.* NIST Standard Reference Database 126. https://www.nist.gov/pml/x-ray-mass-attenuation-coefficients
6. Klein, E. E. et al. (2009). *Task Group 142 report: Quality assurance of medical accelerators.* Med. Phys. 36(9), 4197–4212.
7. Código fuente de pylinac 3.48.0: `pylinac/planar_imaging.py` (clases `LasVegas`, `SNCkV`, `SNCMV`), `pylinac/core/contrast.py` (visibilidad) y `pylinac/core/mtf.py` (rMTF). https://github.com/jrkerns/pylinac
