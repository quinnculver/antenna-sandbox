#yagi3_tune_match.py
import math, necpp
from yagi3_driven_reflector_director import setup_ctx_yagi3, rl_from_ctx, pattern_setup, gain_at_angles

freq, Ld, a, nseg = 300.0, 0.476, 0.0010, 21
best = None

# Sweep reflector length (0.495–0.510 m), director length (0.450–0.470 m),
# and spacing (0.16–0.24 m) in coarse steps
for Lr in [0.495 + 0.005*i for i in range(4)]:      # 0.495, 0.500, 0.505, 0.510
    for Ldir in [0.450 + 0.005*j for j in range(5)]: # 0.450..0.470
        for s in [0.16 + 0.02*k for k in range(5)]: # 0.16,0.18,0.20,0.22,0.24
            ctx = None
            try:
                ctx = setup_ctx_yagi3(freq, Ld, Lr, Ldir, a, s, s, nseg)
                R,X,RL = rl_from_ctx(ctx, 0)
                nT,nP,dth,dph = pattern_setup(ctx, 3.0, 5.0)
                g_fwd = gain_at_angles(ctx, 90.0, 0.0, nT,nP,dth,dph)
                if best is None or (RL > best[0] and g_fwd > 8.0):
                    best = (RL, g_fwd, Lr, Ldir, s, R, X)
            finally:
                if ctx is not None:
                    necpp.nec_delete(ctx)

print("Best (RL-first, keep gain>8 dBi):")
RL,g,Lr,Ldir,s,R,X = best
print(f"Lr={Lr:.3f} m, Ldir={Ldir:.3f} m, spacing={s:.3f} m")
print(f"RL={RL:.2f} dB, G_fwd≈{g:.2f} dBi, Zin≈{R:.1f}+j{X:.1f} Ω")
