"""python demo.py: train on 20 made-up players, test on 8 the model never saw."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from hrfill import fill, train
from simulate import simulate_player

rng = np.random.default_rng(4)
known = [simulate_player(rng) for _ in range(20)]
model = train([(s, h, p["max"]) for p, ss in known for s, h in ss])
new = [simulate_player(rng, 2) for _ in range(8)]

print("Gap      Model  Straight line   (average error, bpm)")
rows = []
for mins in (1, 5, 10):
    e_model, e_line = [], []
    for p, ss in new:
        for speed, hr in ss:
            a = int(rng.integers(300, len(hr) - mins * 60 - 300))
            b = a + mins * 60
            gap = hr.copy()
            gap[a:b] = np.nan
            e_model.append(np.abs(fill(gap, speed, p["max"], model)[0][a:b] - hr[a:b]).mean())
            e_line.append(np.abs(np.interp(np.arange(a, b), [a - 1, b], [hr[a - 1], hr[b]]) - hr[a:b]).mean())
    rows.append((mins, np.mean(e_model), np.mean(e_line)))
    print(f"{mins:2d} min {rows[-1][1]:8.1f} {rows[-1][2]:14.1f}")

p, ss = new[0]
speed, hr = ss[0]
gap = hr.copy()
gap[700:1300] = np.nan
done, _ = fill(gap, speed, p["max"], model)
x = np.arange(len(hr)) / 60
fig, ax = plt.subplots(1, 2, figsize=(12, 4.6), width_ratios=[2.6, 1])
ax[0].axvspan(700 / 60, 1300 / 60, color="#edf3ee")
ax[0].plot(x, hr, color="#9db3a5", lw=1.2, label="What the heart did")
ax[0].plot(x, gap, color="#10241a", lw=1.6, label="Strap reading")
ax[0].plot(x[699:1301], np.linspace(hr[699], hr[1300], 602), "--", color="#1456b8", lw=2, label="Straight line")
ax[0].plot(x[699:1301], done[699:1301], color="#d43a12", lw=2.4, label="Filled from movement")
ax[0].legend(frameon=False, ncol=2, loc="lower center", fontsize=9)
ax[0].set(xlabel="Minutes", ylabel="Heart rate (bpm)", ylim=(60, 210))
ax[0].set_title("The strap drops out for 10 minutes", loc="left", weight="bold")
y = np.arange(3)
ax[1].bar(y - .2, [r[2] for r in rows], .38, color="#1456b8")
ax[1].bar(y + .2, [r[1] for r in rows], .38, color="#d43a12")
for i, r in enumerate(rows):
    ax[1].text(i - .2, r[2] + .2, f"{r[2]:.1f}", ha="center")
    ax[1].text(i + .2, r[1] + .2, f"{r[1]:.1f}", ha="center")
ax[1].set_xticks(y, [f"{r[0]} min gap" for r in rows])
ax[1].set_yticks([])
ax[1].set_title("Average error (bpm)", loc="left", weight="bold")
for a in ax:
    a.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("fill.png", dpi=130)
