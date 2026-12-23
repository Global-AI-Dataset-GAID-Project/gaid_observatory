import numpy as np, potrace
from PIL import Image, ImageFilter
S = 8
raw = Image.open('GAID_Logo.png').convert('L').crop((25, 200, 467, 303))
def up(im, blur): return np.array(im.resize((im.width*S, im.height*S), Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur)))
A = up(raw.filter(ImageFilter.GaussianBlur(0.7)), 3) > 110          # letters and dots, smoothed
Bm = up(raw, 1.2) > 45                                              # everything, thin lines kept
img = Image.fromarray((Bm * 255).astype('uint8'))
opened = np.array(img.filter(ImageFilter.MinFilter(41)).filter(ImageFilter.MaxFilter(41))) > 0
B = Bm & ~opened                                                    # parts thinner than about 5 px
from scipy import ndimage
lab, n = ndimage.label(B)
keep = np.zeros_like(B)
for i, sl in enumerate(ndimage.find_objects(lab), 1):
    comp = lab[sl] == i
    h, w = comp.shape
    if comp.sum() > 900 and max(h, w) > 70 and comp.sum() < 0.6 * h * w:                       # long thin strokes only: the constellation lines
        keep[sl] |= comp
B = np.array(Image.fromarray((keep * 255).astype('uint8')).filter(ImageFilter.MaxFilter(3))) > 0
print('line components kept', int(ndimage.label(keep)[1]), 'of', n)
def trace(mask, amax, tol, turd):
    path = potrace.Bitmap(mask).trace(turdsize=turd, alphamax=amax, opticurve=True, opttolerance=tol)
    out = []
    for c in path:
        pts = [c.start_point] + [g.end_point for g in c.segments]
        xs = [p.x for p in pts]; ys = [p.y for p in pts]
        if min(xs) <= 1 or min(ys) <= 1 or max(xs) >= mask.shape[1]-1 or max(ys) >= mask.shape[0]-1: continue
        f = lambda p: '%.2f %.2f' % (p.x / S, p.y / S)
        out.append('M' + f(c.start_point))
        for g in c.segments:
            out.append(('L' + f(g.c) + 'L' + f(g.end_point)) if g.is_corner else ('C' + f(g.c1) + ' ' + f(g.c2) + ' ' + f(g.end_point)))
        out.append('Z')
    return ''.join(out)
dA = trace(A, 1.3, 0.4, 60); dB = trace(B, 1.0, 0.2, 40)
paths = '<path fill-rule="evenodd" d="%s"/><path d="%s"/>' % (dA, dB)
s = 350 / 433.0; tx, ty = 284 - 4 * s, 20 - 4 * s
open('ais_banner.svg', 'w').write(('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 120" role="img" aria-label="AI in Society"><title>AI in Society</title>'
    '<rect width="940" height="120" fill="#000"/><g fill="#fff" transform="translate(%.3f %.3f) scale(%.5f)">%s</g></svg>') % (tx, ty, s, paths))
open('ais_wordmark.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 442 103" role="img" aria-label="AI in Society"><title>AI in Society</title><g fill="currentColor">%s</g></svg>' % paths)
