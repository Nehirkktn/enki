"""Enki - tekerlekli bacak simulasyonu, klavyeyle surus.
Calistir:  mjpython enki_sur.py
Ok tuslari: yukari/asagi = hiz, sol/sag = donus, Enter = dur"""
import time, pathlib, numpy as np, mujoco

MODEL = pathlib.Path(__file__).with_name("tekerlek.xml")


class Denge:
    """Kaskad kontrolcu. Dis dongu: hiz hatasi -> hedef egim (PI).
    Ic dongu: egim hatasi -> teker torku (PD). Ayri bir dongu donusu yonetir."""

    def __init__(s, m, Kp=5.0, Kd=0.1, Kh=0.2, Ki=0.2, Kyaw=-0.08, tork=0.3):
        s.Kp, s.Kd, s.Kh, s.Ki, s.Kyaw, s.tork = Kp, Kd, Kh, Ki, Kyaw, tork
        s.govde = m.body("enki").id
        s.dt = m.opt.timestep
        s.hiz = 0.0        # hedef ileri hiz (m/s)
        s.donus = 0.0      # hedef donus hizi (rad/s), + = sola
        s.integral = 0.0

    def durum(s, d):
        R = d.xmat[s.govde].reshape(3, 3)
        egim = np.arcsin(np.clip(R[2, 1], -1, 1))      # + = one egik
        w = d.qvel[3:6]                                 # govde cercevesinde acisal hiz
        ileri = -R[:, 1].copy(); ileri[2] = 0
        ileri /= np.linalg.norm(ileri) + 1e-9
        v = float(d.qvel[0:3] @ ileri)
        return egim, w[0], w[2], v

    def adim(s, d):
        egim, egim_hizi, yaw_hizi, v = s.durum(d)
        hata = s.hiz - v
        s.integral = np.clip(s.integral + hata * s.dt, -0.5, 0.5)
        hedef_egim = np.clip(s.Kh * hata + s.Ki * s.integral, -0.2, 0.2)
        u = s.Kp * (egim - hedef_egim) + s.Kd * egim_hizi
        fark = s.Kyaw * (s.donus - yaw_hizi)
        d.ctrl[4] = np.clip(u - fark, -s.tork, s.tork)
        d.ctrl[5] = np.clip(u + fark, -s.tork, s.tork)
        return egim, v


YUKARI, ASAGI, SOL, SAG, ENTER = 265, 264, 263, 262, 257


def main():
    import mujoco.viewer
    m = mujoco.MjModel.from_xml_path(str(MODEL))
    d = mujoco.MjData(m)
    d.qpos[2] = 0.247
    c = Denge(m)
    son_donus = [0.0]

    def tus(k):
        if k == YUKARI: c.hiz = min(c.hiz + 0.1, 0.5)
        elif k == ASAGI: c.hiz = max(c.hiz - 0.1, -0.3)
        elif k == SOL: c.donus, son_donus[0] = 1.0, time.time()
        elif k == SAG: c.donus, son_donus[0] = -1.0, time.time()
        elif k == ENTER: c.hiz, c.donus = 0.0, 0.0
        print(f"\rhiz {c.hiz:+.1f} m/s   ", end="", flush=True)

    with mujoco.viewer.launch_passive(m, d, key_callback=tus) as v:
        v.cam.distance, v.cam.elevation = 1.5, -20
        while v.is_running():
            t0 = time.time()
            if c.donus and time.time() - son_donus[0] > 0.4:
                c.donus = 0.0
            for _ in range(8):                      # 8 x 2 ms = 16 ms
                c.adim(d)
                mujoco.mj_step(m, d)
            v.cam.lookat[:] = d.xpos[c.govde]       # kamera Enki'yi takip eder
            v.sync()
            time.sleep(max(0, 0.016 - (time.time() - t0)))


if __name__ == "__main__":
    main()
