"""Sample the Hunter's whiskers against the solid loupe in chest coordinates."""
import pathlib
import sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/"Art"))
from dragons import Dragon
from performance import HIDE, perform
from sculpt import rotate, mix, rgb

d = Dragon("hunter")
whiskers = np.array([p for p, _, _, bone, _ in d.points if bone == d.bones["moustache"]])
rim = np.array([-.785, 2.292, .806])
start = np.array([-1.053, 1.365, .702])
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
    # Enclose both wood sections and the wider gold caps.
    handle = np.linalg.norm(dist - k[:, None]*axis, axis=1).min() - .088
    return min(edge, handle)


def expressions():
    for name in ("juniper", "ember", "hunter", "collector"):
        actor = d if name == "hunter" else Dragon(name)
        for act in ("idle", "approve" if actor.old else "joy"):
            for phase in (0, .25, .5, .75):
                pose = perform(actor, act, 0, phase)
                hidden = {key for key, (_, _, scale) in pose.items() if scale == HIDE}
                assert ("laugh" in hidden) == (act == "idle")
                assert ("jaw" in hidden) == (act != "idle")
        print(name, "one jaw visible per expression")


def wrist():
    # A stretched arm cap used to cover the digits when the loupe reached
    # the eye. Test the actual forearm vertices in the moving handle frame.
    forearm = np.array([p for p, _, _, bone, _ in d.points if bone == d.bones["lower-1"]])
    hand = np.array([p for p, _, colour, bone, _ in d.points
                     if bone == d.bones["lens"] and colour == rgb(d.skin)])
    knuckles = [hand[abs(hand[:, 1]-y) < .05, 2].max() for y in (1.565, 1.687, 1.809)]
    elbow = np.array(d.pivots["lower-1"])
    pivot = np.array(d.pivots["lens"])
    front = 0
    for act in ("idle", "inspect", "approve", "puzzle"):
        for i in range(36):
            a = perform(d, act, 0, i/36)
            b = perform(d, "inspect", 0, i/36)
            for step in range(11):
                def motion(name):
                    return (mix(x, y, step/10) for x, y in zip(a[name], b[name]))
                delta, q, scale = motion("lower-1")
                q = np.array(q) / np.linalg.norm(q)
                v = (forearm-elbow)*scale
                twice = 2*np.cross(q[:3], v)
                points = v + q[3]*twice + np.cross(q[:3], twice) + elbow + delta
                offset, angles, _ = motion("lens")
                local = (points-pivot-offset) @ matrix(angles).T + pivot
                front = max(front, local[:, 2].max())
    # Require at least one finger radius behind all three leading surfaces,
    # including the halfway pose where the interpolated wrist reaches furthest.
    gap = min(knuckles) - front
    print("knuckle depth ahead of forearm", round(float(gap), 4))
    assert gap > .08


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
    expressions()
    wrist()
    scan()
