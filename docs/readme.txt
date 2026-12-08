Chubby Cherub Redone v1.0
By RetchERezzed

A gameplay and fairness overhaul of Chubby Cherub (NES, USA). It keeps the
original stages, art, music, flight and food, but takes out the cheap deaths:
hearts instead of one-hit deaths, platforms you can see in Hell, slower dog
barks, food from every jewel and a real ending. It is easier, not easy.

FEATURES
- Hearts are health: start with 3; an enemy or bark costs one heart, then 2 seconds of flashing invincibility
- Score extra lives become hearts, up to 5
- Out of hearts: the game's own GAME OVER screen, then you continue from the start of the same stage with 3 hearts; score goes back to 0
- Hell platforms are drawn as brick ledges you can see; the layout, collision and no-flying rule are the same, and dying in Hell is still a free retry
- Dog barks fly at half speed and still reach as far
- A dog hit by GAU can no longer hurt you while it falls away
- Dogs that jump out of the end-of-stage windows cannot hurt you or bark for about 1.4 seconds (the hop out plus about 0.65 seconds after landing)
- STOP sign sections: walking does not drain power while the screen is stopped; flying still does
- Stages 10-12: the hidden jewel spots now sparkle, and every jewel gives food (7 of them gave none)
- Flying drains power a little slower (8 per frame, was 9) and works down to a slightly lower meter: about 22 seconds of flight from a full meter, was 19
- Each lollipop gives 8 GAU shots (was 4, still 9 at most), and GAU shots go farther
- Clearing Stage 12 shows a victory screen and goes back to the title instead of looping to Stage 1

CONTROLS (unchanged)
- B: jump; B in the air: fly
- A: GAU; at a burglar, throw the bone
- Down + B: drop through a ledge
- Start: pause

HOW TO PATCH
Apply "Chubby Cherub Redone v1.0.ips" to your own copy of Chubby Cherub (USA)
with an IPS patcher (Lunar IPS, Floating IPS, or an online patcher such as
ROM Patcher JS). The patch does not touch the 16-byte header, so it works on
both headered versions below. No ROM is included.

Source ROM: Chubby Cherub (USA)
- NES 2.0 header (No-Intro): CRC32 0DE9E456, SHA-256 bc6b2a20465549cadccc598130fcbba0ad2d0ec48d8070a20b69ed36df0ba897
- iNES 1.0 header: CRC32 90F12AC8, SHA-256 4283bdf7efdac14d5c940716d791f8a2de1bce3291c17c1b650a80097bc1bc3b
- Without header: CRC32 77833016

Patched ROM:
- NES 2.0 header: CRC32 605D8D35, SHA-256 d5d73fd719ec60a0ae6ee2a5c109d0b1c06489b097c56cb904dbad075671575e
- iNES 1.0 header: CRC32 FD4543AB, SHA-256 1b45309180c528ffc959d4cf290e35377d1aaa2ba2f6c1a07164ebe8474f95bc
- Without header: CRC32 1A375975

KNOWN ISSUES
- Tested in Mesen 2 with scripted runs of every stage, Hell, the jewels, the windows and the ending; a full hand-played run of all 12 stages has not been done yet
- Two-player mode is untested with hearts
- Dogs stand still while their bark is in the air (as in the original); slower barks mean they stand still a little longer
- Because barks are slower, Hell's enemies move a little differently from the original; the room itself is the same
- Which window hides your friend is still random, as in the original

Source, changelog, technical notes and test report:
https://github.com/RetchERez/Chubby-Cherub-Redone

Chubby Cherub is a trademark of its owners. This is an unofficial fan patch.

                             To my Mom
