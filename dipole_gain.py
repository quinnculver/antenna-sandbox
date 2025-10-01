# dipole_gain_rp.py
import math, necpp

def setup_ctx(freq_mhz=300.0, L=0.50, radius=0.0005, nseg=21):
    ctx = necpp.nec_create()
    necpp.nec_fr_card(ctx, 0, 1, float(freq_mhz), 0.0)
    necpp.nec_gn_card(ctx, 0,0,0,0,0,0,0,0)
    necpp.nec_wire(ctx, 1, int(nseg), 0,0,-L/2, 0,0,L/2, float(radius), 1.0, 1.0)
    necpp.nec_geometry_complete(ctx, 0)
    center_seg = (nseg + 1)//2
    necpp.nec_ex_card(ctx, 0, 1, center_seg, 0, 1.0, 0.0, 0,0,0,0)
    necpp.nec_xq_card(ctx, 0)
    return ctx

def request_rp(ctx, dtheta=2.0, dphi=2.0, theta0=0.0, phi0=0.0):
    # Build a theta/phi grid and ask for dBi (gain_norm=5).
    n_theta = int(180.0 / dtheta) + 1       # 0..180 inclusive
    n_phi   = int(360.0 / dphi)             # 0..360 step, last wraps
    err = necpp.nec_rp_card(ctx,
        0,                 # calc_mode (standard grid)
        n_theta, n_phi,
        0,                 # output_format
        0,                 # normalization
        0, 0,              # D, A
        float(theta0), float(phi0),
        float(dtheta), float(dphi),
        1000.0,            # radial distance
        5                  # gain_norm=5 → dBi required for nec_gain*
    )
    return err, n_theta, n_phi, dtheta, dphi, theta0, phi0

def score(L, a, freq_mhz=300.0, lambda_gain=0.2, nseg=21):
    """
    Scalar objective to maximize:
      score = min(RL, 15 dB) + lambda_gain * Gmax(dBi)
    """
    ctx = necpp.nec_create()
    necpp.nec_fr_card(ctx, 0, 1, float(freq_mhz), 0.0)
    necpp.nec_gn_card(ctx, 0,0,0,0,0,0,0,0)

    # Wire: length L (m) along z, radius a (m)
    necpp.nec_wire(ctx, 1, int(nseg), 0,0,-L/2, 0,0,L/2, float(a), 1.0, 1.0)
    necpp.nec_geometry_complete(ctx, 0)

    # Center voltage source
    center_seg = (nseg + 1)//2
    necpp.nec_ex_card(ctx, 0, 1, center_seg, 0, 1.0, 0.0, 0,0,0,0)

    # Solve
    necpp.nec_xq_card(ctx, 0)

    # Input impedance -> RL
    R = necpp.nec_impedance_real(ctx, 0)
    X = necpp.nec_impedance_imag(ctx, 0)
    Z0 = 50.0
    gamma = (complex(R,X) - Z0) / (complex(R,X) + Z0)
    RL = -20.0 * math.log10(abs(gamma))

    # Radiation pattern grid (dBi) → max gain
    theta0, phi0, dtheta, dphi = 0.0, 0.0, 5.0, 10.0
    n_theta = int(180.0 / dtheta) + 1
    n_phi   = int(360.0 / dphi)
    err = necpp.nec_rp_card(ctx,
        0, n_theta, n_phi,   # mode, grid sizes
        0,                   # output_format
        0,                   # normalization
        0, 0,                # D, A (unused here)
        theta0, phi0,
        dtheta, dphi,
        1000.0,              # radius (far-field)
        5                    # gain_norm=5 → store dBi
    )
    if err != 0:
        necpp.nec_delete(ctx)
        raise RuntimeError(f"nec_rp_card error: {err}")

    Gmax = necpp.nec_gain_max(ctx, 0)

    necpp.nec_delete(ctx)

    s = min(RL, 15.0) + lambda_gain * Gmax
    return s, RL, Gmax

if __name__ == "__main__":
    try:
        ctx = setup_ctx()
        err, nT, nP, dth, dph, t0, p0 = request_rp(ctx)
        if err != 0:
            raise RuntimeError(f"nec_rp_card error: {err}")

        # Max gain from the computed RP (in dBi)
        gmax = necpp.nec_gain_max(ctx, 0)
        #print(f"Max gain ≈ {gmax:.2f} dBi")

        # Example: gain at θ=90°, φ=0° (convert angles → indices)
        ti = int(round((90.0 - t0) / dth))
        pi = int(round((0.0  - p0) / dph)) % nP
        g = necpp.nec_gain(ctx, 0, ti, pi)
        #print(f"Gain(θ=90°, φ=0°) ≈ {g:.2f} dBi")

        # best = None
        # for L in [0.476 + 0.001*i for i in range(9)]:  # 0.476..0.484
        #     s, RL, G = score(L=L, a=0.0005)
        #     print(f"L={L:.3f} m -> RL={RL:.2f} dB, Gmax={G:.2f} dBi, score={s:.2f}")
        #     if best is None or RL > best[1]:
        #         best = (L, RL, G, s)
        # print("BEST:", best)

        bands = [290, 295, 300, 305, 310]

        for f in bands:
            s, RL, G = score(L=0.476, a=0.0005, freq_mhz=f)
            print(f"f={f} MHz -> RL={RL:.2f} dB, Gmax={G:.2f} dBi, score={s:.2f}")


    finally:
        necpp.nec_delete(ctx)