# Technical notes (v1.0)

Every change is in `tools/build.py`. It builds from the clean USA ROM and checks the original bytes before each write, so a wrong source ROM or an overlap stops the build. `release/patch_log.txt` lists every changed byte with its reason.

Mapper 0 (NROM-256): CPU $8000 = file offset $10. New code goes only in $FF padding: $FD00-$FD3F, $FE00-$FF6F and $FFB0-$FFE8.

## RAM used by the game (traced)

| Address | Meaning |
|---|---|
| $40 / $42 | Player Y / X |
| $4C | Flying ($FF) |
| $4D | No-flight flag (power below cutoff, or Hell) |
| $4F | Lives counter; Redone uses it as hearts (HUD draws it) |
| $67 / $68 | Invincibility timer (1 per frame) / blink pattern |
| $69 | $00 normal stage, $40 Hell, $80 Heaven |
| $2A-$2B | Power (16-bit, full = $4000) |
| $50 | Stage 0-11 ($0F Heaven, $10 Hell) |
| $59 / $5A | Scroll fine / screen; $5B = STOP opened |
| $60 | GAU shots |
| $54-$55 | Next extra-life score |
| $02FF | Event flags ($20 death, $40 stage clear, $02 fall to Hell) |
| $0400 + n*$18 | 8 enemy slots: +0 state ($80 active, $40 firing, $20 shot), +5 Y, +6 type, +$0D-$16 bark |
| $0300-$034F | Screen objects (food, items, jewel spots), 4 bytes each |
| $7E | New: hit-invincibility flag (never used by the game) |
| enemy +$17 | New: window-dog grace timer (only cleared by the game, at $93CD) |

## Changes

### Hearts
- $8290: start with 3
- $D2CE -> HIT ($FE00): normal stages only ($69 = 0); if not invincible and 2+ hearts, take one, $67 = 120 frames, blink, set $7E; the last heart goes to the vanilla death; Heaven and Hell keep the vanilla behaviour
- $D1FA -> TOUCH ($FE30): vanilla cut invincibility to 24 frames on any touch; skipped while $7E is set
- $8E6C -> ITEM ($FE40): vanilla P item ($67 = $FF), clears $7E
- $8752 -> SCOREHEART ($FE50): extra life only below 5
- $B24D: Ready screen reads the same table entry as the HUD
- $820B / $820D -> CONTINUE ($FE60): when hearts run out, vanilla GAME OVER ($B415), then 3 hearts, screen/stage-progress/score reset, jump to the stage start ($8215)

### Hell
- Metatile $58 (one-way ledge, map $14 only) = 6A 6A 33 33; metatile $77 (solid) = 6A 6A 6A 6A
- Hell attribute bytes at $F0AB: palette 3 on those cells only
- Collision rule (traced at $8A0B-$8B45): land on tiles >= $40, blocked from below or the side only by >= $59; unchanged

### Dogs
- $9904 -> BARKSLOW ($FFB0): halves both 8.8 bark speeds when a bark is fired (both fire routines end here)
- $9C31 -> BARKLIFE ($FFC8): bark age compared at half rate, so reach is unchanged
- $D2EF -> DEADSKIP ($FD10): the contact loop sees a shot dog (state $20) or a window dog in grace as off-screen; it also counts the grace down (the loop runs every other frame)
- $AA2D -> WINSPAWN ($FD00): window dog (type 9, spawned by the window code at $A9FF) gets grace 42 ticks = 84 frames
- $9946 -> WINGRACE ($FD30): no bark while grace runs

### STOP and power
- STOP: on normal stages, screen 5 stays locked ($8BB8) until every screen object is collected and the item at the left is touched ($8F2A-$8FAC sets $5B)
- $A6F7 -> DRAIN ($FFD0): flying 8 per frame (was 9), walking 2 (vanilla), 0 on screen 5 while $5B = 0 on normal stages
- $A712: flight cutoff $18 -> $16
- $A859: GAU per lollipop 4 -> 8 (cap 9 unchanged); $8D9D: GAU shot lifetime $1A -> $22

### Jewels (Stages 10-12)
- $A1A3 puts one hidden spot (object type $12) on each screen; touching it shows the jewel (type $14, $9F88); collecting the jewel loads food from lists $0C-$0E ($A28F, $A29D, $A2AB; entry = current screen)
- $A579: the hidden spot's tile $F3 (blank) -> $F7 (sparkle)
- List entries that pointed at the empty set 00 -> set $0A (4 food): Stage 11 screens 4 and 7, Stage 12 screens 2, 3, 4, 6 and 10

### Ending
- $814D -> ENDING ($FEA0): after Stage 12's clear, blank screen with the game's font: CONGRATULATIONS!! / ALL YOUR FRIENDS / ARE SAFE / THE END; Start (after 3 s) goes back to the title through the Game Over path ($804C)

## Tools

To build, put your own ROM in `rom/` twice: `clean_ines1.nes` (iNES 1.0 header, CRC32 90F12AC8) and `Chubby Cherub (USA).nes` (the NES 2.0 No-Intro file, whose header the output keeps). Tests need Mesen 2.1.1 in `.tools/mesen211/`.

- `tools/build.py OUT.nes [--groups ...]`: build (groups hell, hearts, ending, dogs, jewels, balance)
- `tools/release.py`: IPS, checksums, zip
- `tools/run.py`: Mesen 2.1.1 test runner (input scripts, pokes, timed holds, RAM logs, traces, read/write watches)
- `tools/regress.py`, `tools/barks.py`, `tools/spawns.py`: stage smoke test, bark timing, enemy spawn logs
- `tools/dis65.py`, `tools/asm65.py`: 6502 disassembler and assembler
