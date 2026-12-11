"""Enki - ahtapot-orumcek govde. Calistir:  mjpython enki_ahtapot.py   (rampali parkur: --parkur)
Ok tuslari: yukari/asagi = ileri/geri, sol/sag = don (basili tut)
Enter = uyu / uyan     Page Up = el salla"""
import sys, time, math, pathlib, numpy as np, mujoco, mujoco.viewer
from yurume import Yurume

MODEL = pathlib.Path(__file__).with_name("ahtapot.xml")
YUKARI, ASAGI, SOL, SAG, ENTER, PAGE_UP = 265, 264, 263, 262, 257, 266


def main():
    if "--parkur" in sys.argv:
        from parkur import uc_rampa
        m = uc_rampa()                         # solda 15, ortada 20, sagda 25 derece
    else:
        m = mujoco.MjModel.from_xml_path(str(MODEL))
    d = mujoco.MjData(m)
    y = Yurume()
    son_donus = [0.0]

    def tus(k):
        if k == YUKARI: y.hiz = min(y.hiz + 0.5, 1.5)
        elif k == ASAGI: y.hiz = max(y.hiz - 0.5, -1.0)
        elif k == SOL: y.donus, son_donus[0] = 1.0, time.time()
        elif k == SAG: y.donus, son_donus[0] = -1.0, time.time()
        elif k == ENTER: y.uyu = not y.uyu
        elif k == PAGE_UP and not y.uyu: y.selam = 2.5
        durum = "uyuyor" if y.uyu else f"hiz {y.hiz:+.1f}"
        print(f"\r{durum}        ", end="", flush=True)

    with mujoco.viewer.launch_passive(m, d, key_callback=tus) as v:
        v.cam.distance, v.cam.elevation, v.cam.azimuth = 1.0, -25, 120
        govde = m.body("enki").id
        while v.is_running():
            t0 = time.time()
            if y.donus and time.time() - son_donus[0] > 0.5:
                y.donus = 0.0
            for _ in range(8):                       # 8 x 2 ms = 16 ms
                R = d.xmat[govde].reshape(3, 3)
                y.egim = math.asin(np.clip(R[2, 1], -1, 1))   # IMU: govdenin one egimi
                y.adim_at(d, m.opt.timestep)
                mujoco.mj_step(m, d)
            v.cam.lookat[:] = d.xpos[govde]
            v.sync()
            time.sleep(max(0, 0.016 - (time.time() - t0)))


if __name__ == "__main__":
    main()
