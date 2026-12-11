"""Ahtapot Enki rampalara cikabiliyor mu?  Calistir:  python rampa_testi.py
Her egim icin 30 saniye ileri yurur ve sonucu yazar."""
import math, numpy as np, mujoco
from yurume import Yurume
from parkur import tek_rampa


def govde_egimi(d):
    R = d.xmat[1].reshape(3, 3)
    return math.asin(np.clip(R[2, 1], -1, 1))      # IMU: + = burun asagi


def dene(aci, sure=30):
    m, ust_y = tek_rampa(aci)
    d, y, dt = mujoco.MjData(m), Yurume(), m.opt.timestep
    y.hiz = 1.5
    for _ in range(int(sure / dt)):
        y.egim = govde_egimi(d)
        y.adim_at(d, dt)
        mujoco.mj_step(m, d)
        R = d.xmat[1].reshape(3, 3)
        if R[2, 2] < 0.34:                           # 70 dereceden fazla yatti
            return "DEVRILDI"
        if d.xpos[1, 1] < ust_y - 0.15:
            return "CIKTI"
    return "takildi"


if __name__ == "__main__":
    for aci in (15, 20, 25, 30):
        print(f"{aci:2d} derece rampa: {dene(aci)}", flush=True)
