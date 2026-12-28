"""Shared SlimSAM model for the standalone lab and the private Appraisal podium."""
from pathlib import Path
import sys

import numpy as np
import onnxruntime as ort
from PIL import Image

HOME = Path(sys.prefix)
N = 384


class Segmenter:
    def __init__(self):
        options = ort.SessionOptions()
        options.intra_op_num_threads = 4
        def model(name):
            return ort.InferenceSession(str(HOME / (name+'.onnx')), options,
                                        providers=['CPUExecutionProvider'])
        self.encoder = model('vision_encoder')
        self.decoder = model('prompt_encoder_mask_decoder')

    def encode(self, image):
        pixels = np.asarray(image.resize((1024,1024), Image.Resampling.BILINEAR),
                            dtype=np.float32)/255
        pixels -= (.485,.456,.406)
        pixels /= (.229,.224,.225)
        return self.encoder.run(None, {'pixel_values':pixels.transpose(2,0,1)[None]})

    def masks(self, features, points):
        coords = np.array([p[:2] for p in points],np.float32)*1024/N
        scores, masks = self.decoder.run(None, {
            'input_points':coords[None,None],
            'input_labels':np.array([[ [p[2] for p in points] ]],np.int64),
            'image_embeddings':features[0], 'image_positional_embeddings':features[1]})
        out = []
        for i in scores[0,0].argsort()[::-1]:
            field = Image.fromarray(masks[0,0,i]).resize((N,N),Image.Resampling.BILINEAR)
            out.append(Image.fromarray((np.asarray(field)>0).astype(np.uint8)*255))
        return out

    def podium(self, rgb):
        image = Image.frombytes("RGB", (N, N), rgb)
        masks = self.masks(self.encode(image), [(N//2, N//2, 1)])
        return portrait(image, masks[0])


def portrait(image, mask):
    """Reject obvious failures. Pack the visible silhouette bottom-up for Unity."""
    bounds = mask.getbbox()
    if not bounds or not mask.getpixel((N//2, N//2)):
        return None
    l, t, r, b = bounds
    coverage = np.count_nonzero(mask) / (N*N)
    if not .018 <= coverage <= .82 or min(l, t, N-r, N-b) < 2:
        return None
    obj = image.crop(bounds).convert("RGBA")
    obj.putalpha(mask.crop(bounds))
    factor = (N-24) / max(obj.size)
    w, h = (max(1, round(v*factor)) for v in obj.size)
    obj = obj.resize((w, h), Image.Resampling.LANCZOS)
    tile = Image.new("RGBA", (N, N))
    tile.paste(obj, ((N-w)//2, (N-h)//2))
    # Clear every hidden RGB channel. No source square goes into the sprite.
    rgba = np.array(tile)
    rgba[rgba[:, :, 3] < 96] = 0
    return rgba[::-1].tobytes()
