"""Rampa sahneleri: ahtapot.xml'e rampa + ustte duzluk ekler."""
import math, pathlib, mujoco

BASE = pathlib.Path(__file__).with_name("ahtapot.xml").read_text()
RENK = "0.45 0.4 0.35 1"


def _rampa(ad, x, aci_deg, en=0.3, L=0.6, bas=0.35):
    a = math.radians(aci_deg)
    h = L / 2 * math.sin(a)
    yc = -bas - L / 2 * math.cos(a)
    ust_y, ust_z = -bas - L * math.cos(a), 2 * h
    return (f'<geom name="{ad}" type="box" size="{en} {L/2} 0.01" pos="{x} {yc:.4f} {h - 0.01*math.cos(a):.4f}" '
            f'euler="{-aci_deg} 0 0" rgba="{RENK}" friction="1.2 0.005 0.0001"/>'
            f'<geom name="{ad}_ust" type="box" size="{en} 1.5 {ust_z/2:.4f}" pos="{x} {ust_y - 1.5:.4f} {ust_z/2:.4f}" rgba="{RENK}"/>'), ust_y


def tek_rampa(aci_deg):
    """Test icin: tek, genis rampa. Donus: (model, rampanin bittigi y)"""
    g, ust_y = _rampa("rampa", 0, aci_deg, en=1.2)
    return mujoco.MjModel.from_xml_string(BASE.replace('<geom name="zemin"', g + '<geom name="zemin"')), ust_y


def uc_rampa():
    """Gorsel parkur: solda 15, ortada 20, sagda 25 derece."""
    g = "".join(_rampa(f"rampa{a}", x, a)[0] for x, a in ((-0.75, 15), (0, 20), (0.75, 25)))
    return mujoco.MjModel.from_xml_string(BASE.replace('<geom name="zemin"', g + '<geom name="zemin"'))
