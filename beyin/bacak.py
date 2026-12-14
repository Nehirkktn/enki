"""Bacak hesabi (ters kinematik). Sadece math kullanir -> MicroPython'da da calisir."""
import math

R_HIP, Z_HIP, C, L1, L2 = 0.10, -0.02, 0.03, 0.09, 0.13
MAX_GERILME = 0.95   # bacak boyunun en fazla %95'i


def ik(px, py, pz, aci):
    """Govde cercevesindeki ayak hedefi -> (kalca, omuz, diz) acilari, radyan."""
    a = math.radians(aci)
    hx, hy = R_HIP * math.cos(a), R_HIP * math.sin(a)
    dx, dy = px - hx, py - hy
    lx = dx * math.cos(-a) - dy * math.sin(-a)
    ly = dx * math.sin(-a) + dy * math.cos(-a)
    q1 = math.atan2(ly, lx)
    r = math.hypot(lx, ly) - C
    h = Z_HIP - pz
    D, MAX = math.hypot(r, h), MAX_GERILME * (L1 + L2)
    if D > MAX:
        r, h = r * MAX / D, h * MAX / D
    oran = (r * r + h * h - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    c3 = max(-1, min(1, oran))   # oran'i -1 ile 1 arasina sikistir
    q3 = math.acos(c3)
    q2 = math.atan2(h, r) - math.atan2(L2 * math.sin(q3), L1 + L2 * math.cos(q3))
    return q1, q2, q3


if __name__ == "__main__":      # simulasyondaki ik ile karsilastir
    import sys, random
    sys.path.insert(0, "sim")
    from yurume import ik as sim_ik
    for _ in range(1000):
        p = (random.uniform(-.3, .3), random.uniform(-.3, .3), random.uniform(-.25, -.05))
        a = random.choice([45, 135, 225, 315])
        fark = max(abs(x - y) for x, y in zip(ik(*p, a), sim_ik(*p, a)))
        assert fark < 1e-9, (p, a, fark)
    print("tamam: 1000 noktada ayni sonuc")
