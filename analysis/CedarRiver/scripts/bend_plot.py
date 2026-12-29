import sys, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
import os
S = os.environ.get("WORK", ".").rstrip("/") + "/"  # work dir: dem/1m/<tile>.tif, bend.npz, bend.png
d = np.load(S + "bend.npz"); z, (x0, x1, y0, y1) = d["z"], d["ext"]
labels = sys.argv[1:]
fig, ax = plt.subplots(figsize=(8, 8))
ax.imshow(np.clip(z, 415, 520), extent=(x0, x1, y0, y1), cmap="terrain", origin="upper")
cs = ax.contour(np.linspace(x0, x1, z.shape[1]), np.linspace(y1, y0, z.shape[0]), z, levels=[425, 430, 435, 440, 450, 470], colors="k", linewidths=0.4)
ax.clabel(cs, fontsize=6)
for i, (lab, c) in enumerate(zip(labels, ("red", "blue", "magenta"))):
    g = d[f"g{i}"]; ax.plot(g[0], g[1], "-o", color=c, ms=2, lw=1, label=lab)
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.legend(loc="lower left"); ax.set_title("1 m DEM, ft (415-520)")
fig.savefig(S + "bend.png", dpi=90)
