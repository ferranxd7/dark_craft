"""Lo de arriba de la lejania (o de las alturas) visto desde arriba, con la luz del noroeste: lee lo que sacan
`ProbarTerreno lejos` o `ProbarTerreno alturas` (n, x0, z0, paso y n*n pares de altura y color).

    python3 tools/mapa/arriba.py /tmp/lj/a.bin /tmp/lj/a.png
"""
import struct, sys
import numpy as np
from PIL import Image
f = open(sys.argv[1], 'rb')
n, x0, z0, paso = struct.unpack('>iiii', f.read(16))
d = np.frombuffer(f.read(), dtype=[('h', '>f4'), ('c', '>i4')])
h = d['h'].astype(np.float32).reshape(n, n); c = d['c'].astype(np.int64).reshape(n, n)
rgb = np.stack([(c >> 16) & 255, (c >> 8) & 255, c & 255], -1).astype(np.float32)
gx = np.gradient(h, axis=1) / paso; gz = np.gradient(h, axis=0) / paso
luz = np.clip(1 - 0.5 * (gx + gz), 0.4, 1.4)
img = np.clip(rgb * luz[..., None], 0, 255).astype(np.uint8)
im = Image.fromarray(img)
esc = max(1, 1024 // n)
im = im.resize((n * esc, n * esc), Image.NEAREST)
im.save(sys.argv[2]); print(sys.argv[2], im.size, 'alto max', h.max())
