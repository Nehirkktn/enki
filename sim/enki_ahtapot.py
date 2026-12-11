"""Enki - ahtapot-orumcek govde.
Calistir:  mjpython enki_ahtapot.py            (duz zemin)
           mjpython enki_ahtapot.py 20         (20 derecelik rampa; 15, 25 ... de olur)
Ok tuslari BASILI TUT: yukari = ileri, asagi = geri, sol/sag = don. Biraktiginda durur.
Enter = uyu / uyan     Page Up (Fn + yukari) = el salla"""
import sys, time, math, pathlib, numpy as np, mujoco, mujoco.viewer
from yurume import Yurume

MODEL = pathlib.Path(__file__).with_name("ahtapot.xml")
YUKARI, ASAGI, SOL, SAG, ENTER, PAGE_UP = 265, 264, 263, 262, 257, 266
BIRAKMA = 0.35          # tusa bu kadar sure basilmazsa Enki durur (saniye)


def main():
    egim = next((float(a) for a in sys.argv[1:] if a.replace(".", "").isdigit()), 0)
    if egim:
        from parkur import tek_rampa
        m, _ = tek_rampa(egim)
    else:
        m = mujoco.MjModel.from_xml_path(str(MODEL))
    d = mujoco.MjData(m)
    y = Yurume()
    son = {"yurume": 0.0, "donus": 0.0}

    def tus(k):
        t = time.time()
        if k == YUKARI: y.hiz, son["yurume"] = 1.5, t
        elif k == ASAGI: y.hiz, son["yurume"] = -1.0, t
        elif k == SOL: y.donus, son["donus"] = 1.0, t
        elif k == SAG: y.donus, son["donus"] = -1.0, t
        elif k == ENTER: y.uyu = not y.uyu
        elif k == PAGE_UP and not y.uyu: y.selam = 2.5

    with mujoco.viewer.launch_passive(m, d, key_callback=tus) as v:
        v.cam.distance, v.cam.elevation, v.cam.azimuth = 1.0, -25, 120
        govde = m.body("enki").id
        while v.is_running():
            t0 = time.time()
            if t0 - son["yurume"] > BIRAKMA: y.hiz = 0.0      # tus birakildi -> dur
            if t0 - son["donus"] > BIRAKMA: y.donus = 0.0
            for _ in range(8):                                # 8 x 2 ms = 16 ms
                R = d.xmat[govde].reshape(3, 3)
                y.egim = math.asin(np.clip(R[2, 1], -1, 1))   # IMU: govdenin one egimi
                y.adim_at(d, m.opt.timestep)
                mujoco.mj_step(m, d)
            v.cam.lookat[:] = d.xpos[govde]
            v.sync()
            time.sleep(max(0, 0.016 - (time.time() - t0)))


if __name__ == "__main__":
    main()
