"""Tek dokunac deneyi.  Calistir:  mjpython dokunac_deney.py
yukari/asagi = kivril / ac        Enter = sertles / yumusa (jamming)
Page Up = ucuna 100 g yuk         Page Down = tutus gucu: nazik / orta / guclu"""
import time, pathlib, numpy as np, mujoco, mujoco.viewer
from dokunac_kontrol import Dokunac

MODEL = pathlib.Path(__file__).with_name("dokunac.xml")
YUKARI, ASAGI, ENTER, PAGE_UP, PAGE_DOWN = 265, 264, 257, 266, 267
GUC = [("nazik", 1.5), ("orta", 3.0), ("guclu", 30.0)]   # kablo kuvvet limiti (N)


def tutus_kuvveti(m, d, hedef):
    f, top = np.zeros(6), 0.0
    for i in range(d.ncon):
        c = d.contact[i]
        if hedef in (c.geom1, c.geom2):
            mujoco.mj_contactForce(m, d, i, f)
            top += f[0]
    return top


def main():
    m = mujoco.MjModel.from_xml_path(str(MODEL))
    d = mujoco.MjData(m)
    c = Dokunac(m, d)
    cubuk = m.geom("cubuk").id
    yuk, guc = [False], [2]

    def ayarla():
        lim = GUC[guc[0]][1]
        m.actuator_forcerange[:] = [-lim, lim]

    def tus(k):
        if k == YUKARI: c.kivrilma = min(c.kivrilma + 0.25, 1.0)
        elif k == ASAGI: c.kivrilma = max(c.kivrilma - 0.25, 0.0)
        elif k == ENTER: c.sertlik = 0.0 if c.sertlik else 1.0
        elif k == PAGE_UP: yuk[0] = not yuk[0]
        elif k == PAGE_DOWN: guc[0] = (guc[0] + 1) % 3; ayarla()

    ayarla()
    with mujoco.viewer.launch_passive(m, d, key_callback=tus) as v:
        v.cam.lookat[:] = (0.1, 0, 0.35)
        v.cam.distance, v.cam.azimuth, v.cam.elevation = 0.6, 90, -8
        sayac = 0
        while v.is_running():
            t0 = time.time()
            for _ in range(16):                     # 16 x 1 ms
                d.xfrc_applied[c.uc, 2] = -0.98 if yuk[0] else 0.0
                c.adim(d, m.opt.timestep)
                mujoco.mj_step(m, d)
            sayac += 1
            if sayac % 15 == 0:
                print(f"\rkivrilma {c.kivrilma:.2f} | {'SERT' if c.sertlik else 'yumusak'} | "
                      f"guc: {GUC[guc[0]][0]:5s} | cubuga uygulanan kuvvet {tutus_kuvveti(m, d, cubuk):5.1f} N"
                      f"{' | 100 g yuk' if yuk[0] else ''}      ", end="", flush=True)
            v.sync()
            time.sleep(max(0, 0.016 - (time.time() - t0)))


if __name__ == "__main__":
    main()
