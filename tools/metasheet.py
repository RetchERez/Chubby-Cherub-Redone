"""Render every metatile (4 tiles at $B8C1+id*4: TL, BL, TR, BR? order checked by renderer) in each BG palette."""
import sys
sys.path.insert(0, __import__('os').path.dirname(__file__))
from chrsheet import tile, NESPAL
from PIL import Image, ImageDraw
rom = open(sys.argv[1],'rb').read(); dump = open(sys.argv[2],'rb').read()
pal = dump[0x1800:0x1810]
c = lambda a: rom[a-0x8000+0x10]
S = 3; N = 0x78
img = Image.new('RGB', (4*(16*18+6)*S, (8*20+14)*S), (60,0,60))
dr = ImageDraw.Draw(img)
for p in range(4):
    cols = [NESPAL[pal[0]]] + [NESPAL[pal[p*4+i]] for i in (1,2,3)]
    ox = p*(16*18+6)
    for m in range(N):
        t = [c(0xB8C1+m*4+k) for k in range(4)]
        # renderer: column pass Y=0/1 (left/right), rows from Y then Y+2 -> order [TL, TR, BL, BR]
        mx, my = ox + (m%16)*18, 14 + (m//16)*20
        for k, (dx, dy) in enumerate([(0,0),(8,0),(0,8),(8,8)]):
            px = tile(rom, 1, t[k])
            for r in range(8):
                for x in range(8):
                    img.paste(cols[px[r][x]], ((mx+dx+x)*S, (my+dy+r)*S, (mx+dx+x+1)*S, (my+dy+r+1)*S))
        dr.text(((mx)*S, (my+16)*S), '%02X' % m, fill=(255,255,0))
    dr.text((ox*S+4, 2), 'pal %d' % p, fill=(255,255,255))
img.save(sys.argv[3])
