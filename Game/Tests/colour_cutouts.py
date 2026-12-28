"""Run in the Shield Lab environment. Fixtures are generated in memory only."""
import pathlib
import sys
import unittest

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "Host"))
from cutouts import Segmenter, N, portrait


def cap():
    # Off-centre red cap with a cream ring and a yellow mark near its top.
    image = Image.new("RGB", (N, N), (115, 136, 148))
    draw = ImageDraw.Draw(image)
    draw.ellipse((74, 39, 350, 315), fill="#92172a")
    draw.ellipse((78, 42, 346, 309), fill="#d82835", outline="#fd5961", width=7)
    draw.ellipse((125, 89, 299, 263), outline="#fff9e0", width=12)
    draw.polygon([(212, 54), (188, 83), (236, 83)], fill="#ffe177")
    return image.tobytes()


class Cutouts(unittest.TestCase):
    def test_model_output(self):
        data = Segmenter().podium(cap())
        self.assertIsNotNone(data)
        self.assertEqual(len(data), N*N*4)
        tile = np.frombuffer(data, dtype="uint8").reshape(N, N, 4)
        self.assertTrue(np.all(tile[tile[:, :, 3] == 0] == 0))
        self.assertEqual(tile[20, 20, 3], 0)
        self.assertGreater(tile[N//2, N//2, 0], 170)
        # Yellow mark at the top in the source must be at high Y in Unity.
        self.assertGreater(tile[330, N//2, 1], 140)
        self.assertLess(tile[N-330, N//2, 1], 100)

    def test_bad_masks_fall_back(self):
        frame = Image.frombytes("RGB", (N, N), cap())
        for bounds in (None, (12, 17, 150, 147), (187, 190, 199, 196),
                       (0, 45, 254, 270), (5, 5, 376, 378)):
            mask = Image.new("L", (N, N))
            if bounds:
                ImageDraw.Draw(mask).rectangle(bounds, fill=255)
            self.assertIsNone(portrait(frame, mask))


if __name__ == "__main__":
    unittest.main()
