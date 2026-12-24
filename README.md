# Heart rate gap fill

**Keeps the hardest sessions usable when a heart rate strap slips.**

![A ten-minute gap filled from movement, and the error against a straight line](fill.png)

## Why it matters

Straps slip most in contact, so the sessions staff most want to understand have the worst data. Drawing a straight line across the gap hides every hard effort inside it.

On eight made-up players the model had never seen:

| Gap | Straight line | Filled from movement |
|---|---|---|
| 1 min | 3.3 bpm off | **1.6 bpm off** |
| 5 min | 13.5 bpm off | **3.0 bpm off** |
| 10 min | 14.0 bpm off | **2.9 bpm off** |

Made-up data is cleaner than a real strap, so expect bigger errors in practice.

## How it works

1. Finds seconds that can't be trusted: missing, too low, frozen or spiking.
2. Estimates heart rate from recent movement at four time scales.
3. Shifts the estimate so it meets the real readings on both sides.
4. Returns a mask of filled seconds, so an estimate is never mistaken for a reading.

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest
```

## Data

Every player and number here is made up by the code in this repo.

More projects: [live portfolio](https://toginky.github.io/sports-science-portfolio/)

<sub>Directed by Kit, built with AI coding tools.</sub>
