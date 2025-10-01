#opt_random.py
import random
from dipole_gain import score  # uses your working necpp pipeline

# Search space (meters)
L_MIN, L_MAX = 0.42, 0.52
A_MIN, A_MAX = 0.0003, 0.0010  # 0.3–1.0 mm wire radius

def rand_in(lo, hi):
    return lo + (hi - lo) * random.random()

if __name__ == "__main__":
    random.seed(0)  # reproducible
    trials = 30

    best = None
    for t in range(1, trials + 1):
        L = rand_in(L_MIN, L_MAX)
        a = rand_in(A_MIN, A_MAX)
        s, RL, G = score(L=L, a=a)
        if best is None or s > best[0]:
            best = (s, L, a, RL, G)
        print(f"[{t:02d}/{trials}] L={L:.4f} m, a={a*1e3:.3f} mm "
              f"-> score={s:.2f}, RL={RL:.2f} dB, Gmax={G:.2f} dBi")

    s, L, a, RL, G = best
    print("\nBEST:")
    print(f"L={L:.4f} m, a={a*1e3:.3f} mm -> score={s:.2f}, RL={RL:.2f} dB, Gmax={G:.2f} dBi")
