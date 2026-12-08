"""Render CHR bank tiles with each BG palette from a dump. python tools/chrsheet.py ROM DUMP OUT.png [bank]"""
import sys
from PIL import Image, ImageDraw
NESPAL = [(84,84,84),(0,30,116),(8,16,144),(48,0,136),(68,0,100),(92,0,48),(84,4,0),(60,24,0),(32,42,0),(8,58,0),(0,64,0),(0,60,0),(0,50,60),(0,0,0),(0,0,0),(0,0,0),
(152,150,152),(8,76,196),(48,50,236),(92,30,228),(136,20,176),(160,20,100),(152,34,32),(120,60,0),(84,90,0),(40,114,0),(8,124,0),(0,118,40),(0,102,120),(0,0,0),(0,0,0),(0,0,0),
(236,238,236),(76,154,236),(120,124,236),(176,98,236),(228,84,236),(236,88,180),(236,106,100),(212,136,32),(160,170,0),(116,196,0),(76,208,32),(56,204,108),(56,180,204),(60,60,60),(0,0,0),(0,0,0),
(236,238,236),(168,204,236),(188,188,236),(212,178,236),(236,174,236),(236,174,212),(236,180,176),(228,196,144),(204,210,120),(180,222,120),(168,226,144),(152,226,180),(160,214,228),(160,162,160),(0,0,0),(0,0,0)]
def tile(rom, bank, t):
    o = 0x8010 + bank*0x1000 + t*16
    d = rom[o:o+16]
    return [[((d[r]>>(7-x))&1) | (((d[r+8]>>(7-x))&1)<<1) for x in range(8)] for r in range(8)]
if __name__ == '__main__':
    rom = open(sys.argv[1],'rb').read(); dump = open(sys.argv[2],'rb').read()
    bank = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    pal = dump[0x1800:0x1810]
    S = 3
    img = Image.new('RGB', (4*(16*9+4)*S, (16*9+12)*S), (40,40,40))
    dr = ImageDraw.Draw(img)
    for p in range(4):
        cols = [NESPAL[pal[0]]] + [NESPAL[pal[p*4+i]] for i in (1,2,3)]
        ox = p*(16*9+4)
        for t in range(256):
            px = tile(rom, bank, t)
            tx, ty = ox + (t%16)*9, 12 + (t//16)*9
            for r in range(8):
                for x in range(8):
                    img.paste(cols[px[r][x]], ((tx+x)*S, (ty+r)*S, (tx+x+1)*S, (ty+r+1)*S))
        dr.text((ox*S+4, 4), 'pal %d' % p, fill=(255,255,255))
    img.save(sys.argv[3])
