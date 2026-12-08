"""Build Chubby Cherub: Redone from the clean ROM. Every change checks the original bytes first.

python tools/build.py OUT.nes [--groups hell,game]   (default: all groups)
Source: rom/clean_ines1.nes (USA, iNES 1.0 header, CRC32 90F12AC8).
"""
import argparse, pathlib, zlib, hashlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from asm65 import asm

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / 'rom' / 'clean_ines1.nes'
SRC_CRC = 0x90F12AC8

HELL_MAP = 0xEFEB          # map $14, column-major 16 x 12 metatile ids, then 64 attribute bytes
HELL_ATTR = HELL_MAP + 0xC0  # 8 bytes per 32-px column; byte 0 (HUD row) is never uploaded
PLATFORM_PAL = 3           # BG palette 3 = $01 $10 $32 $0F (grey / light / black), already loaded everywhere


def off(cpu):
    return cpu - 0x8000 + 0x10


def hell_attributes(rom):
    """Palette 3 for every 16x16 cell holding metatile $58 or $77; all other quadrants keep their bits."""
    edits = []
    attr = bytearray(rom[off(HELL_ATTR):off(HELL_ATTR) + 64])
    orig = bytes(attr)
    for x in range(16):
        for m in range(12):
            if rom[off(HELL_MAP) + x * 12 + m] not in (0x58, 0x77):
                continue
            ty = 6 + 2 * m                    # map row 0 starts at tile row 6 (y 48)
            r, bottom = ty // 4, (ty % 4) >= 2
            assert 1 <= r <= 7
            shift = (2 if x % 2 else 0) + (4 if bottom else 0)
            i = (x // 2) * 8 + r
            attr[i] = (attr[i] & ~(3 << shift)) | (PLATFORM_PAL << shift)
    return [(HELL_ATTR, orig, bytes(attr))]


# (cpu address, original bytes, new bytes, why)
GROUPS = {
    'hell': [
        (0xBA21, '33 33 33 33', '6A 6A 33 33', 'metatile $58 (Hell one-way step): half-height brick ledge, tiles of metatile $4F'),
        (0xBA9D, '33 33 33 33', '6A 6A 6A 6A', 'metatile $77 (Hell solid floor/blocks): brick, tiles of metatile $05'),
        'hell_attributes',
    ],
    # Hearts = the game's own lives counter $4F (HUD draws up to 6). Normal stages only ($69 == 0).
    'hearts': [
        (0x8290, '02', '03', 'start with 3 hearts (initial $4F, both players)'),
        (0xD2CE, 'A5 67 D0 0C', '20 00 FE 60', 'enemy contact -> HIT'),
        (0xD1FA, 'A9 18 85 67', '20 30 FE EA', 'touch while invincible -> TOUCH'),
        (0x8E6C, 'A9 FF 85 67', '20 40 FE EA', 'invincibility item -> ITEM'),
        (0x8752, 'E6 4F 4C', '4C 50 FE', 'score extra life -> SCOREHEART (cap 5)'),
        (0xB24D, 'BD 58 B2', 'BD 57 B2', 'Ready/clear screen: draw $4F hearts like the HUD (vanilla drew $4F+1 lives; $4F >= 1 there)'),
        (0x820B, '10', 'D0', 'death flow: keep playing while hearts remain (BPL -> BNE)'),
        (0x820D, '20 15 B4 AD E0 02 30 15', '4C 60 FE EA EA EA EA EA', 'out of hearts -> CONTINUE'),
        ('asm', 0xFE00, """
HIT:            ; enemy contact (vanilla: if $67 = 0 then die)
  LDA $67
  BNE hdone     ; invincible: nothing
  LDA $69
  BNE lethal    ; Heaven/Hell keep vanilla (fall out / free retry)
  LDA $4F
  CMP #$02
  BCC lethal    ; last heart: vanilla death, whose own DEC $4F empties it
  DEC $4F
  LDA #$78      ; 120 frames = 2 s
  STA $67
  LDA #$55      ; blink every frame at once
  STA $68
  LDA #$01
  STA $7E       ; hit-invincibility flag
  JSR $C9FA
  RTS
lethal:
  LDA #$20
  STA $02FF
  LDA #$60
  STA $24
  JSR $C9FA
hdone:
  RTS
""", 'HIT: one heart per enemy contact on normal stages, 2 s invincibility'),
        ('asm', 0xFE30, """
TOUCH:          ; vanilla cut to $18 frames, skipped during hit invincibility
  LDA $7E
  BNE tdone
  LDA #$18
  STA $67
tdone:
  RTS
""", 'TOUCH: vanilla invincibility cut only for the item'),
        ('asm', 0xFE40, """
ITEM:
  LDA #$FF
  STA $67
  LDA #$00
  STA $7E
  RTS
""", 'ITEM: vanilla invincibility item, clears hit flag'),
        ('asm', 0xFE50, """
SCOREHEART:
  LDA $4F
  CMP #$05
  BCS full
  INC $4F
full:
  JMP $C9E0
""", 'SCOREHEART: score extra life adds a heart, max 5'),
        ('asm', 0xFE60, """
CONTINUE:       ; all hearts gone: vanilla GAME OVER screen, then restart this stage
  LDA #$FF
  STA $4F
  JSR $B415
  LDA #$03
  STA $4F
  LDA #$00
  STA $5A
  STA $5B
  STA $56
  STA $57
  STA $58
  STA $5D
  STA $5E
  LDA #$08
  STA $5F
  LDA #$E7      ; extra-life threshold back to start (999 = 9990 pts)
  STA $54
  LDA #$03
  STA $55
  LDA #$00
  LDX $1F
  BNE p2
  STA $2D       ; P1 score
  STA $2E
  JMP $8215
p2:
  STA $2F       ; P2 score
  STA $30
  JMP $8215
""", 'CONTINUE: Game Over screen, score reset, restart current stage with 3 hearts'),
    ],
    # Proper ending: after Stage 12's clear sequence the game would wrap to Stage 1 ($5C += 8 harder loop)
    'ending': [
        (0x814D, 'A5 5C 18', '4C A0 FE', 'stage 12 cleared -> ENDING (no forced loop)'),
        ('asm', 0xFEA0, """
ENDING:
  JSR $861F     ; NMI off (sound engine stops with it)
  JSR $8614     ; rendering off
  LDA #$00
  STA $4015     ; silence the APU
  JSR $868F     ; sprite buffer -> hidden
  LDA #$07
  STA $4014     ; OAM DMA from $0700
  LDA #$33
  STA $11
  LDA #$20
  JSR $863B     ; blank nametable 0 (game's own fill)
  LDA $2002
  LDX #$00
eline:
  LDA etext,X
  BEQ eshown
  STA $2006
  INX
  LDA etext,X
  STA $2006
  INX
  LDA etext,X
  TAY
  INX
echr:
  LDA etext,X
  STA $2007
  INX
  DEY
  BNE echr
  JMP eline
eshown:
  LDA #$00
  STA $2005
  STA $2005
  LDA #$10      ; BG tiles from $1000, NMI off
  STA $2000
  LDA #$1A
  STA $2001
  LDA #$B4      ; show for 3 s before Start is accepted
  STA $11
ewait:
  JSR evbl
  DEC $11
  BNE ewait
epress:
  JSR evbl
  JSR epad0
  AND #$10      ; Start
  BEQ epress
erel:
  JSR evbl
  JSR epad0
  AND #$10
  BNE erel      ; wait for release so the title does not see it
  LDA #$FF      ; same path as Game Over -> title
  STA $22
  JMP $804C
evbl:
  BIT $2002
  BPL evbl
  RTS
epad0:          ; read pad 1 into $10: A B Sel Start U D L R = bit 7..0
  LDA #$01
  STA $4016
  LDA #$00
  STA $4016
  LDX #$08
epad:
  LDA $4016
  LSR A
  ROL $10
  DEX
  BNE epad
  LDA $10
  RTS
etext:
  .db $21,$28,16
  .text "CONGRATULATIONS!"
  .db $21,$A8,16
  .text "ALL YOUR FRIENDS"
  .db $21,$EC,8
  .text "ARE SAFE"
  .db $22,$6C,7
  .text "THE END"
  .db $00
""", 'ENDING: native-font victory screen, Start returns to the title'),
    ],
    # Dogs: defeated enemies harmless, barks at half speed (same reach)
    'dogs': [
        (0xD2EF, 'BD 05 04', '20 10 FD', 'player-vs-enemy loop: read Y through DEADSKIP'),
        ('asm', 0xFD10, """
DEADSKIP:       ; report the enemy as off-screen (Y $F0) so the contact check skips it
  LDA $0400,X
  AND #$20      ; state $20 = shot by GAU (only $D286 sets it)
  BNE skip
  LDA $69
  BNE alive     ; Heaven/Hell: no window grace
  LDA $0417,X   ; window-dog grace (slot byte +$17: only the screen-load clear at $93CD touches it in vanilla)
  BEQ alive
  DEC $0417,X   ; counts down once per frame here (this loop runs every frame from $841A)
  BNE skip
alive:
  LDA $0405,X
  RTS
skip:
  LDA #$F0
  RTS
""", 'DEADSKIP: a dog shot by GAU, or a window dog in its grace time, cannot hurt Chubby'),
        (0xAA2D, 'A9 09 9D 06 04', '20 00 FD EA EA', 'window dog spawned -> WINSPAWN'),
        ('asm', 0xFD00, """
WINSPAWN:       ; vanilla LDA #$09 / STA $0406,X plus grace
  LDA #$2A      ; 42 ticks of the 30 Hz contact loop = 84 frames: ~45 hopping out, then ~0.65 s after landing
  STA $0417,X
  LDA #$09
  STA $0406,X
  RTS
""", 'WINSPAWN: a dog from a window gets a grace timer'),
        (0x9946, 'BD 0D 04', '20 30 FD', 'fire check (types 5,8,9,A,E) -> WINGRACE'),
        ('asm', 0xFD30, """
WINGRACE:       ; return N set (no bark) while the grace timer runs (DEADSKIP counts it down)
  LDA $69
  BNE wnorm
  LDA $0417,X
  BEQ wnorm
  LDA #$80
  RTS
wnorm:
  LDA $040D,X   ; vanilla: bark already in flight -> BMI no new bark
  RTS
""", 'WINGRACE: window dogs do not bark during their grace time'),
        (0x9904, 'A9 40 1D 00 04', '20 B0 FF EA EA', 'bark fired (both fire routines) -> BARKSLOW'),
        ('asm', 0xFFB0, """
BARKSLOW:       ; halve both 8.8 bark speeds; then vanilla LDA #$40 / ORA $0400,X
  LSR $0413,X
  ROR $0412,X
  LSR $0415,X
  ROR $0414,X
  LDA #$40
  ORA $0400,X
  RTS
""", 'BARKSLOW: barks fly at half speed'),
        (0x9C31, 'BD 16 04 C5 5C', '20 C8 FF EA EA', 'bark lifetime check -> BARKLIFE'),
        ('asm', 0xFFC8, """
BARKLIFE:       ; lifetime counter compared at half rate: twice as long = same range at half speed
  LDA $0416,X
  LSR A
  CMP $5C
  RTS
""", 'BARKLIFE: half-speed barks keep their original reach'),
    ],
    # Stages 10-12: each screen has a hidden trigger (object type $12, inserted at $A1A3); touching it
    # shows a jewel (type $14), and collecting the jewel loads that screen's food from lists $0C-$0E
    # ($A28F/$A29D/$A2AB, entry = screen $5A). Entry 00 = empty set = a jewel with no food.
    'jewels': [
        (0xA579, 'F3', 'F7', 'jewel trigger drawn with the native sparkle tile (was blank tile $F3)'),
        (0xA2A1, '00', '0A', 'Stage 11 screen 4 jewel: no food -> set $0A (4 food)'),
        (0xA2A4, '00', '0A', 'Stage 11 screen 7 jewel: no food -> set $0A'),
        (0xA2AD, '00', '0A', 'Stage 12 screen 2 jewel: no food -> set $0A'),
        (0xA2AE, '00', '0A', 'Stage 12 screen 3 jewel: no food -> set $0A'),
        (0xA2AF, '00', '0A', 'Stage 12 screen 4 jewel: no food -> set $0A'),
        (0xA2B1, '00', '0A', 'Stage 12 screen 6 jewel: no food -> set $0A'),
        (0xA2B5, '00', '0A', 'Stage 12 screen 10 jewel: no food -> set $0A'),
    ],
    # Balance carried from v1.9 (user-tested feel): power drain, flight cutoff, GAU candy/lifetime
    'balance': [
        (0xA6F7, 'A0 02 A5 4C F0 02 A0 09', '20 D0 FF EA EA EA EA EA', 'power drain amount -> DRAIN'),
        ('asm', 0xFFD0, """
DRAIN:          ; per-frame power drain into Y (vanilla: 9 flying, 2 otherwise)
  LDY #$08      ; flying: 9 -> 8
  LDA $4C
  BNE dret
  LDY #$02      ; walking: vanilla 2
  LDA $69
  BNE dret      ; Heaven/Hell unchanged
  LDA $5B
  BNE dret      ; STOP already opened
  LDA $5A
  CMP #$05
  BNE dret
  LDY #$00      ; STOP section (screen 5 locked until the gate item is touched): no ground drain
dret:
  RTS
""", 'DRAIN: flight 8/frame; no ground drain inside the STOP section'),
        (0xA712, '18', '16', 'no-flight cutoff (power high byte) $18 -> $16: full meter flies 22.4 s vs 19.0 s'),
        (0xA859, '04', '08', 'GAU per candy 4 -> 8'),
        (0x8D9D, '1A', '22', 'GAU shot lifetime $1A -> $22'),
    ],
}


def build(groups):
    rom = bytearray(SRC.read_bytes())
    assert zlib.crc32(rom) & 0xFFFFFFFF == SRC_CRC, 'source ROM is not the clean USA ROM with iNES 1.0 header'
    log = []
    for g in groups:
        for e in GROUPS[g]:
            if isinstance(e, tuple) and e[0] == 'asm':
                _, org, src, why = e
                code, _ = asm(org, src)
                items = [(org, bytes([0xFF]) * len(code), code, why)]
            elif e == 'hell_attributes':
                items = [(a, o, n, 'Hell attribute bytes: palette 3 on platform cells') for a, o, n in hell_attributes(rom)]
            else:
                a, o, n, why = e
                items = [(a, bytes.fromhex(o), bytes.fromhex(n), why)]
            for a, o, n, why in items:
                cur = bytes(rom[off(a):off(a) + len(o)])
                assert cur == o, 'original bytes differ at $%04X: %s' % (a, cur.hex())
                rom[off(a):off(a) + len(n)] = n
                log.append('%s $%04X %s -> %s  %s' % (g, a, o.hex(' ').upper(), n.hex(' ').upper(), why))
    return bytes(rom), log


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--groups', default=','.join(GROUPS))
    a = ap.parse_args()
    rom, log = build(a.groups.split(','))
    # test/release ROMs keep the user's NES 2.0 header (standard controller declared; Mesen needs it for input)
    hdr = (ROOT / 'rom' / 'Chubby Cherub (USA).nes').read_bytes()[:16]
    rom = hdr + rom[16:]
    pathlib.Path(a.out).write_bytes(rom)
    print('\n'.join(log))
    print('CRC32 %08X  SHA-256 %s' % (zlib.crc32(rom) & 0xFFFFFFFF, hashlib.sha256(rom).hexdigest()))
