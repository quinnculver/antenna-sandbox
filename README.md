# Antenna Sandbox (Python + necpp)

Experiments with thin-wire antennas using the `necpp` Python wrapper for NEC2++.

## Files
- `dipole_gain.py` — Half-wave dipole, computes Zin, return loss (RL), and gain.
- `plot_rl.py` — Sweep frequency, saves RL vs f plot.
- `opt_random.py` / `opt_refine.py` — Simple optimization over dipole length and radius.
- `yagi2_driven_reflector.py` — 2-element Yagi (driven + reflector).
- `yagi3_driven_reflector_director.py` — 3-element Yagi (driven + reflector + director).
- `yagi3_tune_match.py` — Coarse tuning sweep of 3-element Yagi.

## Results (high-level)
- **Dipole (~300 MHz):** RL ≈ 15 dB, Gmax ≈ 2.1 dBi.  
- **2-element Yagi:** Gmax ≈ 6 dBi, F/B ≈ 10 dB, RL ≈ 9 dB.  
- **3-element Yagi:** Gmax ≈ 9.3 dBi, F/B ≈ 9 dB, RL poor (≈4–9 dB).

## How to run
```bash
python dipole_gain.py
python plot_rl.py
python yagi2_driven_reflector.py
python yagi3_driven_reflector_director.py
