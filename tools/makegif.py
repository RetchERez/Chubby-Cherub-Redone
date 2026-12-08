"""Clips of PNG frames -> one GIF at 2x native, every 4th NES frame (15 fps), shared palette.
python tools/makegif.py OUT.gif DIR:FIRST:LAST [DIR:FIRST:LAST ...]   (frames DIR/f<n>.png, step 4, LAST exclusive)"""
import sys, os
from PIL import Image
out = sys.argv[1]
fr = []
for clip in sys.argv[2:]:
    d, a, b = clip.rsplit(':', 2)
    fr += [Image.open(os.path.join(d, 'f%d.png' % f)).convert('RGB') for f in range(int(a), int(b), 4)]
cols = sorted(set(c for im in fr for _, c in im.getcolors(1 << 16)))
pimg = Image.new('P', (1, 1)); pimg.putpalette([v for c in cols for v in c] + [0] * (768 - 3 * len(cols)))
q = [im.quantize(palette=pimg, dither=Image.Dither.NONE).resize((im.width * 2, im.height * 2), Image.NEAREST) for im in fr]
dur = [60 if i % 3 == 2 else 70 for i in range(len(q))]   # 70,70,60 ms = 66.7 ms average, 15 fps
q[0].save(out, save_all=True, append_images=q[1:], duration=dur, loop=0, optimize=True)
print(len(q), 'frames', sum(dur) / 1000, 's', len(cols), 'colors', os.path.getsize(out) // 1024, 'KB')
