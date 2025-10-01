#yagi2_driven_reflector.py
import math, necpp

def setup_ctx_yagi2(freq_mhz=300.0, Ld=0.476, Lr=0.500, a=0.0010, spacing=0.20, nseg=21):
    """
    Two-element Yagi (driven + reflector), wires parallel to z, spaced along +x.
    - Driven at x=0 (tag=1), reflector at x=-spacing (tag=2), both centered at origin in z.
    - Only the driven element is fed at its center segment.
    """
    ctx = necpp.nec_create()

    # 1) Geometry: ground (free space) + two wires
    necpp.nec_gn_card(ctx, 0,0,0,0,0,0,0,0)
    # Driven (tag=1) along z, centered at (x=0, y=0)
    necpp.nec_wire(ctx, 1, nseg, 0.0,0.0,-Ld/2,  0.0,0.0,Ld/2,  a, 1.0, 1.0)
    # Reflector (tag=2) along z, shifted to x = -spacing
    necpp.nec_wire(ctx, 2, nseg, -spacing,0.0,-Lr/2,  -spacing,0.0,Lr/2,  a, 1.0, 1.0)
    necpp.nec_geometry_complete(ctx, 0)

    # 2) Excitation: voltage source at center of driven (tag=1, mid segment)
    center = (nseg + 1)//2
    necpp.nec_ex_card(ctx, 0, 1, center, 0, 1.0, 0.0, 0,0,0,0)

    # 3) Frequency then solve
    necpp.nec_fr_card(ctx, 0, 1, float(freq_mhz), 0.0)
    necpp.nec_xq_card(ctx, 0)

    return ctx

def rl_from_ctx(ctx, freq_idx=0, Z0=50.0):
    R = necpp.nec_impedance_real(ctx, freq_idx)
    X = necpp.nec_impedance_imag(ctx, freq_idx)
    gamma = (complex(R,X) - Z0) / (complex(R,X) + Z0)
    RL = -20*math.log10(abs(gamma))
    return R, X, RL

def pattern_setup(ctx, dtheta=2.0, dphi=2.0):
    """Request RP grid so nec_gain(...) works (returns dBi)."""
    nT = int(180.0/dtheta) + 1
    nP = int(360.0/dphi)
    err = necpp.nec_rp_card(ctx, 0, nT, nP, 0, 0, 0, 0, 0.0, 0.0, dtheta, dphi, 1000.0, 5)
    if err != 0:
        raise RuntimeError(f"nec_rp_card error: {err}")
    return nT, nP, dtheta, dphi

def gain_at_angles(ctx, theta_deg, phi_deg, nT, nP, dtheta, dphi, t0=0.0, p0=0.0):
    ti = max(0, min(nT-1, int(round((theta_deg - t0)/dtheta))))
    pi = int(round((phi_deg   - p0)/dphi)) % nP
    return necpp.nec_gain(ctx, 0, ti, pi)  # dBi

if __name__ == "__main__":
    # Start with simple, classic Yagi choices
    freq = 300.0         # MHz
    Ld   = 0.476         # m (driven ~ tuned from your dipole work)
    Lr   = 0.500         # m (reflector ~ 5% longer)
    a    = 0.0010        # m (1.0 mm radius wire)
    s    = 0.20          # m (≈ 0.2 λ spacing at 300 MHz)
    nseg = 21

    ctx = None
    try:
        ctx = setup_ctx_yagi2(freq_mhz=freq, Ld=Ld, Lr=Lr, a=a, spacing=s, nseg=nseg)

        # Match metric
        R, X, RL = rl_from_ctx(ctx, 0)
        print(f"Zin(driven) = {R:.2f} + j{X:.2f} Ω   RL = {RL:.2f} dB")

        # Pattern & gains
        nT, nP, dth, dph = pattern_setup(ctx, dtheta=2.0, dphi=2.0)
        # Define forward = +x (theta=90°, phi=0°), back = -x (theta=90°, phi=180°)
        g_fwd = gain_at_angles(ctx, 90.0, 0.0,   nT, nP, dth, dph)
        g_back= gain_at_angles(ctx, 90.0, 180.0, nT, nP, dth, dph)
        gmax  = necpp.nec_gain_max(ctx, 0)
        fbr   = g_fwd - g_back  # dB (difference since values are already in dBi)

        print(f"G_max ≈ {gmax:.2f} dBi")
        print(f"G_forward(90°,0°) ≈ {g_fwd:.2f} dBi   G_back(90°,180°) ≈ {g_back:.2f} dBi   F/B ≈ {fbr:.2f} dB")

    finally:
        if ctx is not None:
            necpp.nec_delete(ctx)
