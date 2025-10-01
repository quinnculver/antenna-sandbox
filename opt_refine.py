#opt_refine.py
import random
from dipole_gain import score

best_L, best_a = 0.4708, 0.000953  # from your random run
random.seed(1)

def jitter(x, span):  # symmetric jitter with clamp
    return x + (random.random()*2 - 1)*span

L_span = 0.010   # ±1 cm
a_span = 0.0002  # ±0.2 mm
trials = 40

best = None
for t in range(1, trials+1):
    L = max(0.42, min(0.52, jitter(best_L, L_span)))
    a = max(0.0003, min(0.0010, jitter(best_a, a_span)))
    s, RL, G = score(L=L, a=a)
    if best is None or s > best[0]:
        best = (s, L, a, RL, G)
    print(f"[{t:02d}] L={L:.4f} m, a={a*1e3:.3f} mm -> score={s:.2f}, RL={RL:.2f} dB, Gmax={G:.2f} dBi")

s, L, a, RL, G = best
print("\nBEST (local):")
print(f"L={L:.4f} m, a={a*1e3:.3f} mm -> score={s:.2f}, RL={RL:.2f} dB, Gmax={G:.2f} dBi")
