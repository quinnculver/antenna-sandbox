#yagi3_driven_reflector_director.py
import math, necpp

def setup_ctx_yagi3(freq_mhz=300.0,
                    Ld=0.476, Lr=0.500, Ldir=0.460,
                    a=0.0010, s_ref=0.20, s_dir=0.20,
                    nseg=21):
    """
    3-element Yagi: reflector, driven, director
    - Wires parallel to z, placed along x axis
    - Reflector at x=-s_ref, driven at x=0, director at x=+s_dir
    - Only driven is fed
    """
    ctx = necpp.nec_create()

    # Geometry
    necpp.nec_gn_card(ctx, 0,0,0,0,0,0,0,0)
    # Reflector (tag=1)
    necpp.nec_wire(ctx, 1, nseg, -s_ref,0.0,-Lr/2, -s_ref,0.0,Lr/2, a, 1.0, 1.0)
    # Driven (tag=2)
    necpp.nec_wire(ctx, 2, nseg, 0.0,0.0,-Ld/2, 0.0,0.0,Ld/2, a, 1.0, 1.0)
    # Director (tag=3)
    necpp.nec_wire(ctx, 3, nseg, s_dir,0.0,-Ldir/2, s_dir,0.0,Ldir/2, a, 1.0, 1.0)
    necpp.nec_geometry_complete(ctx, 0)

    # Excitation on driven
    center = (nseg+1)//2
    necpp.nec_ex_card(ctx, 0, 2, center, 0, 1.0, 0.0, 0,0,0,0)

    # Frequency and solve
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
    nT = int(180.0/dtheta) + 1
    nP = int(360.0/dphi)
    err = necpp.nec_rp_card(ctx, 0, nT, nP, 0, 0, 0, 0, 0.0, 0.0, dtheta, dphi, 1000.0, 5)
    if err != 0:
        raise RuntimeError(f"nec_rp_card error: {err}")
    return nT, nP, dtheta, dphi

def gain_at_angles(ctx, theta_deg, phi_deg, nT, nP, dtheta, dphi, t0=0.0, p0=0.0):
    ti = max(0, min(nT-1, int(round((theta_deg - t0)/dtheta))))
    pi = int(round((phi_deg - p0)/dphi)) % nP
    return necpp.nec_gain(ctx, 0, ti, pi)

if __name__ == "__main__":
    freq = 300.0
    Ld, Lr, Ldir = 0.476, 0.500, 0.460
    a, s_ref, s_dir, nseg = 0.0010, 0.20, 0.20, 21

    ctx = None
    try:
        ctx = setup_ctx_yagi3(freq, Ld, Lr, Ldir, a, s_ref, s_dir, nseg)
        R, X, RL = rl_from_ctx(ctx)
        print(f"Zin(driven) = {R:.2f} + j{X:.2f} Ω   RL = {RL:.2f} dB")

        nT, nP, dth, dph = pattern_setup(ctx)
        g_fwd = gain_at_angles(ctx, 90.0, 0.0, nT,nP,dth,dph)
        g_back= gain_at_angles(ctx, 90.0,180.0, nT,nP,dth,dph)
        gmax  = necpp.nec_gain_max(ctx, 0)
        fbr   = g_fwd - g_back

        print(f"G_max ≈ {gmax:.2f} dBi")
        print(f"G_forward ≈ {g_fwd:.2f} dBi, G_back ≈ {g_back:.2f} dBi, F/B ≈ {fbr:.2f} dB")

    finally:
        if ctx is not None:
            necpp.nec_delete(ctx)
