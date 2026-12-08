# Test report (v1.0)

All tests ran in Mesen 2.1.1 (test runner, Lua scripts in `tools/run.py`) on the final patched ROM or the build that introduced the change. Pokes are used only to set up a test (warp a stage, open a window) and are named below. A full hand-played run of all 12 stages has not been done.

| Area | Test | Result |
|---|---|---|
| Hearts | Walk into Stage 1 enemies with no cheats | Hit at f482 takes 3 -> 2 hearts, $67 = 120; next hit exactly 120 frames later (2 -> 1); last heart starts the death |
| Game Over | Let hearts run out | GAME OVER screen, then Stage 1 restarts with 3 hearts and score 0 |
| Score hearts | Next extra-life score poked low | 3 -> 4 hearts; starting at 5 stays 5 |
| Shot dogs | GAU ammo held, fire at Stage 1 dog | Dog killed (state $A0), falls away; DEADSKIP path runs every check, no hit taken |
| Barks | Bark speed and life measured | Type 07: 2.15 -> 1.08 px per frame, life 20 -> 37 frames (same reach) |
| Window dogs | Stage 1 end, windows forced ($0603-$0605) and opened ($63), Chubby held on the dog | Original: hit and bark on the first frame. Redone: no hit and no bark until grace ends (about 84 frames), then normal |
| STOP | Stage 2 screen 5 lock | Power frozen while walking; flying drains 8 per frame; drain back to 2 per frame once $5B is set |
| Jewels | Stage 12 screen 0 and screen 3 (warped by checkpoint) | Spot sparkles; touching it shows the jewel; screen 0 jewel gives 6 food; screen 3 jewel gave none before, now 4 |
| Hell | 1800 frames of the same inputs, hell group alone vs original | Player position and state identical every frame; leaving Hell gives identical RAM, nametables and palette |
| Hell, full build | Same inputs, final build vs original | Collision identical; dogs move differently because they stand still longer while slower barks fly |
| Ending | Stage 12 clear (stage poked to 12, clear flag set) | Victory screen at f880, Start returns to the title, holding Start does not start a game |
| All stages | Each of the 12 stages run 2400 frames with jumps, flight and GAU (invincibility and power held) | All keep running; several runs fell into Hell and came back |

Not tested: two-player mode with hearts; a complete hand-played run; every window combination.
