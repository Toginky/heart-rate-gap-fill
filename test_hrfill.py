import numpy as np

from hrfill import fill, find_bad, train
from simulate import simulate_player


def test_finds_zeros_frozen_values_and_spikes():
    hr = 140 + np.sin(np.arange(200))
    hr[10:15] = 0
    hr[50:80] = 151.0
    hr[120] = 199
    bad = find_bad(hr)
    assert bad[10:15].all() and bad[50:80].all() and bad[120]
    assert bad.sum() == 5 + 30 + 1


def test_fill_beats_a_straight_line_and_leaves_good_data_alone():
    rng = np.random.default_rng(0)
    model = train([(s, h, p["max"]) for p, ss in (simulate_player(rng, 2) for _ in range(8)) for s, h in ss])
    model_err, line_err = [], []
    for _ in range(4):
        p, [(speed, hr)] = simulate_player(rng, 1)
        gap = hr.copy()
        gap[600:1200] = np.nan
        out, mask = fill(gap, speed, p["max"], model)
        assert np.array_equal(out[~mask], hr[~mask])
        model_err.append(np.abs(out - hr)[600:1200].mean())
        line_err.append(np.abs(np.linspace(hr[599], hr[1200], 602)[1:-1] - hr[600:1200]).mean())
    assert np.mean(model_err) < np.mean(line_err)
