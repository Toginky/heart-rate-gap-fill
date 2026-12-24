"""Made-up speed and heart rate, once a second. No real players."""
import numpy as np


def simulate_player(rng, sessions=3, minutes=35):
    p = dict(rest=rng.uniform(75, 95), max=rng.uniform(184, 204), gain=rng.uniform(.8, 1.1),
             up=rng.uniform(30, 50), down=rng.uniform(55, 85))
    return p, [simulate_session(p, rng, minutes) for _ in range(sessions)]


def simulate_session(p, rng, minutes):
    n = minutes * 60
    speed = np.zeros(n)
    i = 0
    while i < n:
        work, rest = int(rng.integers(40, 240)), int(rng.integers(30, 120))
        speed[i:i + work] = rng.uniform(1.8, 4.6)
        speed[i + work:i + work + rest] = rng.uniform(0.2, 1.2)
        i += work + rest
    speed = np.clip(speed + rng.normal(0, .5, n), 0, None)
    hr, h, drift = np.empty(n), p["rest"] + 15, 0.0
    for t in range(n):
        drift += 6 / 3600
        target = min(p["max"], p["rest"] + drift + p["gain"] * 27 * speed[t])
        h += (target - h) / (p["up"] if target > h else p["down"])
        hr[t] = h
    return speed, hr + rng.normal(0, 1.2, n)
