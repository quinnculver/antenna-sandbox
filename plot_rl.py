#plot_rl.py
import math, necpp
import matplotlib.pyplot as plt

def rl_sweep(L=0.476, a=0.0005, f0=290.0, step=5.0, n=5):
    ctx = necpp.nec_create()
    freqs, RLs = [], []
    try:
        # geometry
        necpp.nec_gn_card(ctx, 0,0,0,0,0,0,0,0)
        necpp.nec_wire(ctx, 1, 21, 0,0,-L/2, 0,0,L/2, a, 1.0, 1.0)
        necpp.nec_geometry_complete(ctx, 0)
        necpp.nec_ex_card(ctx, 0, 1, 11, 0, 1.0, 0.0, 0,0,0,0)

        # frequency sweep
        necpp.nec_fr_card(ctx, 0, n, float(f0), float(step))

        Z0 = 50.0
        for i in range(n):
            necpp.nec_xq_card(ctx, i)
            R = necpp.nec_impedance_real(ctx, i)
            X = necpp.nec_impedance_imag(ctx, i)
            gamma = (complex(R,X) - Z0) / (complex(R,X) + Z0)
            RL = -20*math.log10(abs(gamma))
            freqs.append(f0 + i*step)
            RLs.append(RL)
    finally:
        necpp.nec_delete(ctx)
    return freqs, RLs

if __name__ == "__main__":
    freqs, RLs = rl_sweep()
    plt.plot(freqs, RLs, marker='o')
    plt.xlabel("Frequency (MHz)")
    plt.ylabel("Return Loss (dB)")
    plt.title("Dipole RL vs. Frequency")
    plt.grid(True)
    plt.savefig("rl_vs_f.png", dpi=150)
    # plt.show()
