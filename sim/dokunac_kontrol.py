import numpy as np, mujoco


class Dokunac:
    """kivrilma: 0 (duz) .. 1 (tam kivrik)  -> iki kablo (alt ceker, ust birakir)
    sertlik : 0 (yumusak) .. 1 (sert)     -> jamming: kol, kablolarin istedigi sekle toplanip kilitlenir
    Not: iki kabloyu birlikte germek cok omurlu bir kolu tek basina sertlestirmez
    (kol S seklinde sarkabilir). Kahve telvesi + vakum gibi bir jamming katmani gerekir."""
    KABLO_KP, DELTA = 300.0, 0.08
    YUMUSAK_K, SERT_K = 0.01, 15.0           # eklem basina Nm/rad

    def __init__(s, m, d):
        s.m = m
        mujoco.mj_forward(m, d)
        s.L0 = d.ten_length[:2].copy()
        s.eklemler = [m.joint(f"eklem{i}") for i in range(m.njnt)]
        s.qadr = np.array([j.qposadr[0] for j in s.eklemler])
        s.jid = np.array([j.id for j in s.eklemler])
        s.uc = m.body(f"omur{m.njnt - 1}").id
        s.kivrilma = 0.0
        s.sertlik = 1.0      # dokunac sert ve dumduz baslar
        s._sert = 1.0
        s._kilit = None
        # kablolar tam cekildiginde her omurun egilecegi aci (esit dagilim)
        off = np.array([m.site(f"u{i}").pos[2] for i in range(m.njnt)])
        s.tam_kivrik = np.full(m.njnt, np.radians(21))   # tam kivrik = yaklasik 300 derece sarmal
        for a in range(2):
            m.actuator_gainprm[a, 0] = s.KABLO_KP
            m.actuator_biasprm[a, 1] = -s.KABLO_KP

    def adim(s, d, dt):
        s._sert += (s.sertlik - s._sert) * min(1.0, dt / 0.3)
        k = s.YUMUSAK_K * (s.SERT_K / s.YUMUSAK_K) ** s._sert
        s.m.jnt_stiffness[s.jid] = k
        if s.sertlik < 0.5:                     # yumusak: sekil serbest
            s.m.qpos_spring[s.qadr] = d.qpos[s.qadr]
            s._kilit = None
        elif s.kivrilma > 0.01:                 # bir seye sarilmis: o anki sekliyle kilitlen (kavrama)
            if s._kilit is None:
                s._kilit = d.qpos[s.qadr].copy()
            s.m.qpos_spring[s.qadr] = s._kilit          # sikmadan, oldugu gibi kilitle
        else:                                   # duz istendi: dumduz toparlan ve kilitlen
            s._kilit = None
            s.m.qpos_spring[s.qadr] = 0.0
        d.ctrl[0] = s.L0[0] + s.kivrilma * s.DELTA
        d.ctrl[1] = s.L0[1] - s.kivrilma * s.DELTA
