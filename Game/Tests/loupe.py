"""Sample the Hunter's whiskers against the solid loupe in chest coordinates."""
import pathlib
import sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/"Art"))
from dragons import Dragon
from performance import perform
from sculpt import rotate, mix

d = Dragon("hunter")
whiskers = np.array([p for p, _, _, bone, _ in d.points if bone == d.bones["moustache"]])
rim = np.array([-.785, 2.292, .806])
start = np.array([-1.022, 1.468, .716])
axis = np.array([-.85, 2.033, .793]) - start


def matrix(angles):
    return np.array([rotate(v, angles) for v in np.eye(3)])


def clearance(a, b, t, pitch):
    def motion(name):
        offset, angles, _ = (mix(x, y, t) for x, y in zip(a[name], b[name]))
        return np.array(offset), matrix(angles)
    pivot = d.pivots["moustache"]
    offset, turn = motion("moustache")
    tips = (whiskers - pivot) @ turn + pivot + offset
    offset, turn = motion("head")
    tips = (tips - d.head) @ matrix((-pitch, 0, 0)) @ turn + d.head + offset
    pivot = d.pivots["lens"]
    offset, turn = motion("lens")
    tips = (tips - pivot - offset) @ turn.T + pivot
    delta = tips - rim
    # Include outer trim, handle and the offset highlight ring.
    radius = np.hypot(delta[:, 0], delta[:, 1])
    edge = min((np.hypot(radius-r, delta[:, 2]-z)-w).min()
               for r, z, w in ((.329, 0, .055), (.272, .021, .041), (.32, .064, .02)))
    dist = tips - start
    k = np.clip((dist @ axis)/(axis @ axis), 0, 1)
    handle = np.linalg.norm(dist - k[:, None]*axis, axis=1).min() - .082
    return min(edge, handle)


def scan():
    for action in ("idle", "approve", "puzzle", "inspect"):
        closest = 10
        for i in range(36):
            a = perform(d, action, 0, i/36)
            b = perform(d, "inspect", 0, i/36)
            for step in range(11):
                t = step/10
                for pitch in (2, 6, 9):
                    closest = min(closest, clearance(a, b, t, pitch))
        print(action, "minimum sampled gap", round(float(closest), 4))
        assert closest > .025


if __name__ == "__main__":
    scan()
