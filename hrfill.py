"""Find bad heart rate and fill it from movement."""
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor


def find_bad(hr, hold=20, spike=25):
    """True where a strap reading can't be trusted: missing, too low, frozen or spiking."""
    hr = np.asarray(hr, float)
    bad = ~np.isfinite(hr) | (hr < 50)
    same = 0
    for i in range(1, len(hr)):
        same = same + 1 if hr[i] == hr[i - 1] else 0
        if same >= hold - 1:
            bad[i - same:i + 1] = True
    good = np.flatnonzero(~bad)
    for a, b, c in zip(good, good[1:], good[2:]):
        if abs(hr[b] - hr[a]) > spike and abs(hr[b] - hr[c]) > spike:
            bad[b] = True
    return bad


def features(speed, hr_max):
    """Recent movement at several time scales, plus time and the player's max."""
    cols = []
    for tau in (15, 40, 90, 240):
        s, out = 0.0, np.empty(len(speed))
        for i, v in enumerate(speed):
            s += (v - s) / tau
            out[i] = s
        cols.append(out)
    return np.column_stack(cols + [np.arange(len(speed)) / 60, np.full(len(speed), hr_max)])


def train(sessions):
    """sessions: list of (speed, hr, hr_max) with clean straps."""
    X = np.vstack([features(s, m)[::5] for s, _, m in sessions])
    y = np.concatenate([h[::5] for _, h, _ in sessions])
    return HistGradientBoostingRegressor(max_iter=150, random_state=0).fit(X, y)


def fill(hr, speed, hr_max, model, short=5):
    """Return (filled heart rate, mask of filled seconds)."""
    hr = np.array(hr, float)
    bad = find_bad(hr)
    if not bad.any():
        return hr, bad
    good = np.flatnonzero(~bad)
    guess = model.predict(features(speed, hr_max))
    # shift the estimate so it meets real readings on both sides of a gap
    near = [np.median((hr - guess)[g]) for g in (good[(good > i - 15) & (good <= i)] for i in good)]
    line = np.interp(np.arange(len(hr)), good, hr[good])
    moved = guess + np.interp(np.arange(len(hr)), good, near)
    edges = np.flatnonzero(np.diff(np.concatenate(([0], bad.astype(int), [0]))))
    for a, b in zip(edges[::2], edges[1::2]):
        hr[a:b] = line[a:b] if b - a <= short else moved[a:b]
    return hr, bad
