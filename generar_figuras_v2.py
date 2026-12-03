"""
Genera las figuras de fundamento_teorico_v2.md (09 a 13).

Las figuras 09, 11 y 13 usan los valores reales que calcula pylinac sobre
las imagenes demo. Las figuras 10 y 12 son simulaciones didacticas.

Ejecucion:
    python generar_figuras_v2.py
"""

import warnings

import matplotlib.pyplot as plt
import numpy as np

from pylinac import LasVegas, LeedsTOR, SNCkV, SNCMV

warnings.filterwarnings("ignore")

AZUL, NARANJA, AQUA, AMARILLO = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
GRIS = "#52514e"
plt.rcParams.update({
    "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb",
    "axes.edgecolor": GRIS, "axes.labelcolor": "#0b0b0b",
    "xtick.color": GRIS, "ytick.color": GRIS,
    "axes.spines.top": False, "axes.spines.right": False,
    "grid.color": "#e4e3df", "font.size": 10,
})
UMBRAL_V = 100


def analizar(clase):
    f = clase.from_demo_image()
    f.analyze(low_contrast_threshold=0.05, high_contrast_threshold=0.5,
              visibility_threshold=UMBRAL_V)
    return f


fantomas = {c.__name__: analizar(c) for c in (LeedsTOR, SNCkV, SNCMV, LasVegas)}


# ---------------------------------------------------------------- Figura 09
# Diagrama contraste-detalle del Las Vegas con la curva de visibilidad = 100
lv = fantomas["LasVegas"]
dpmm = lv.image.dpmm
diam = np.array([2 * r.radius / dpmm for r in lv.low_contrast_rois])
cont = np.array([r.contrast for r in lv.low_contrast_rois])
vista = np.array([r.passed_visibility for r in lv.low_contrast_rois])
sigma = np.median([r.std for r in lv.low_contrast_rois])

fig, ax = plt.subplots(figsize=(7.5, 5))
d = np.linspace(1, 15, 200)
r_px = d / 2 * dpmm
ax.plot(d, UMBRAL_V * sigma / (np.sqrt(np.pi) * r_px), color=GRIS, lw=2, ls="--",
        label="Visibilidad = 100 (con el ruido mediano)")
ax.scatter(diam[vista], cont[vista], s=70, color=AZUL, edgecolor="#fcfcfb",
           lw=2, label="ROI vista", zorder=3)
ax.scatter(diam[~vista], cont[~vista], s=70, color=NARANJA, marker="X",
           edgecolor="#fcfcfb", lw=1, label="ROI no vista", zorder=3)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xticks([1.5, 2, 3, 5, 7, 10, 13]); ax.set_xticklabels(["1.5", "2", "3", "5", "7", "10", "13"])
ax.set_xlabel("Diametro de la ROI (mm, plano del isocentro)")
ax.set_ylabel("Contraste de Michelson")
ax.set_title("Las Vegas (demo): diagrama contraste-detalle", loc="left")
ax.grid(True, which="major")
ax.legend(frameon=False)
fig.tight_layout(); fig.savefig("09_contraste_detalle_lasvegas.png", dpi=200); plt.close(fig)


# ---------------------------------------------------------------- Figura 10
# Simulacion del criterio de Rose: mismo ruido, distinto tamano y contraste
rng = np.random.default_rng(1)
n, s = 120, 0.02
filas = [0.06, 0.03, 0.015]           # contraste (Weber) de cada fila
radios = [3, 6, 12]                   # radio en pixeles de cada columna
fig, axs = plt.subplots(3, 3, figsize=(7.5, 7.8))
yy, xx = np.mgrid[:n, :n]
for i, c in enumerate(filas):
    for j, r in enumerate(radios):
        img = np.ones((n, n))
        img[(xx - n / 2) ** 2 + (yy - n / 2) ** 2 <= r ** 2] *= 1 + c
        img += rng.normal(0, s, img.shape)
        v = c * np.sqrt(np.pi * r ** 2) / s
        axs[i, j].imshow(img, cmap="gray", vmin=1 - 4 * s, vmax=1 + 4 * s)
        axs[i, j].set_xticks([]); axs[i, j].set_yticks([])
        axs[i, j].set_title("C=%.3f  r=%d px\nSNR de Rose = %.1f" % (c, r, v), fontsize=9)
fig.suptitle("Simulacion: un objeto se detecta cuando C·√A/σ supera ~5 (Rose)", fontsize=11)
fig.tight_layout(); fig.savefig("10_simulacion_rose.png", dpi=200); plt.close(fig)


# ---------------------------------------------------------------- Figura 11
# rMTF medida de los tres fantomas con pares de lineas + Nyquist de cada uno
fig, ax = plt.subplots(figsize=(8, 5))
for nombre, color, etiqueta in (("LeedsTOR", AZUL, "Leeds TOR (kV)"),
                                ("SNCkV", AQUA, "SNC kV-QA (kV)"),
                                ("SNCMV", NARANJA, "SNC MV-QA (MV)")):
    f = fantomas[nombre]
    x, y = list(f.mtf.norm_mtfs.keys()), list(f.mtf.norm_mtfs.values())
    ax.plot(x, y, color=color, lw=2, marker="o", ms=7, mec="#fcfcfb", mew=2, label=etiqueta)
    ax.axvline(f.image.dpmm / 2, color=color, lw=1, ls=":")
ax.text(1.95, 0.93, "Nyquist kV\n1.93 lp/mm", color=GRIS, fontsize=9)
ax.text(1.14, 0.93, "Nyquist MV\n1.12 lp/mm", color=GRIS, fontsize=9)
for p in (0.8, 0.5, 0.3):
    ax.axhline(p, color="#c3c2b7", lw=1)
    ax.text(2.45, p + 0.01, "%d %%" % (p * 100), color=GRIS, fontsize=9)
ax.set_xlim(0, 2.6); ax.set_ylim(0, 1.05)
ax.set_xlabel("Frecuencia espacial (lp/mm)"); ax.set_ylabel("rMTF")
ax.set_title("rMTF medida por pylinac en las imagenes demo", loc="left")
ax.legend(frameon=False, loc="lower left")
fig.tight_layout(); fig.savefig("11_rmtf_comparacion_nyquist.png", dpi=200); plt.close(fig)


# ---------------------------------------------------------------- Figura 12
# Metodo pico-valle: perfil de barras borroso + ruido
x = np.linspace(0, 10, 2000)                      # mm
fig, axs = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True)
for ax, f_lp, titulo in ((axs[0], 0.5, "Barras gruesas (0.5 lp/mm)"),
                         (axs[1], 1.6, "Barras finas (1.6 lp/mm)")):
    barras = 0.5 + 0.3 * np.sign(np.sin(2 * np.pi * f_lp * x))
    k = np.exp(-0.5 * (np.linspace(-2, 2, 401) / 0.25) ** 2); k /= k.sum()
    borrosa = np.convolve(barras, k, mode="same")
    ruidosa = borrosa + rng.normal(0, 0.015, x.size)
    m = (x > 1.5) & (x < 8.5)
    ax.plot(x[m], barras[m], color="#c3c2b7", lw=1.5, label="Objeto")
    ax.plot(x[m], ruidosa[m], color=AZUL, lw=1, label="Imagen (borrosa + ruido)")
    ax.axhline(ruidosa[m].max(), color=NARANJA, lw=1, ls="--")
    ax.axhline(ruidosa[m].min(), color=NARANJA, lw=1, ls="--")
    M = (ruidosa[m].max() - ruidosa[m].min()) / (ruidosa[m].max() + ruidosa[m].min())
    ax.set_title("%s\nM = (max-min)/(max+min) = %.2f" % (titulo, M), fontsize=10)
    ax.set_xlabel("Posicion (mm)")
axs[0].set_ylabel("Senal"); axs[0].legend(frameon=False, fontsize=8, loc="lower left")
fig.tight_layout(); fig.savefig("12_pico_valle.png", dpi=200); plt.close(fig)


# ---------------------------------------------------------------- Figura 13
# PIU medida frente a la que predice solo el ruido: 100(1 - 2.326 sigma/media)
fig, ax = plt.subplots(figsize=(6.5, 5))
for (nombre, f), color in zip(fantomas.items(), (AZUL, AQUA, NARANJA, AMARILLO)):
    med, pred = [], []
    for r in f.low_contrast_rois:
        lo, hi = r.percentile(1), r.percentile(99)
        med.append(100 * (1 - (hi - lo) / (hi + lo)))
        pred.append(100 * (1 - 2.326 * r.std / r.pixel_value))
    ax.scatter(pred, med, s=55, color=color, edgecolor="#fcfcfb", lw=1.5,
               label=f.common_name, zorder=3)
lim = [88, 100.5]
ax.plot(lim, lim, color=GRIS, lw=1, ls="--", label="medida = predicha")
ax.set_xlim(lim); ax.set_ylim(lim)
ax.set_xlabel("PIU predicha solo por el ruido (%)")
ax.set_ylabel("PIU calculada por pylinac (%)")
ax.set_title("La PIU de cada ROI la decide el ruido", loc="left")
ax.legend(frameon=False, loc="lower right"); ax.grid(True)
fig.tight_layout(); fig.savefig("13_piu_vs_ruido.png", dpi=200); plt.close(fig)

print("Figuras 09 a 13 guardadas.")
