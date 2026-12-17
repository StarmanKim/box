# png/ → webp/ (전경은 알파 채널 유지)
import glob, os
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(D, 'webp'), exist_ok=True)
for p in sorted(glob.glob(os.path.join(D, 'png', '*.png'))):
    name = os.path.basename(p)[:-4]
    im = Image.open(p)
    out = os.path.join(D, 'webp', name + '.webp')
    if '-near-' in name:
        im.convert('RGBA').save(out, 'WEBP', quality=82, alpha_quality=92, method=6)
    else:
        im.convert('RGB').save(out, 'WEBP', quality=80, method=6)
print('done')
