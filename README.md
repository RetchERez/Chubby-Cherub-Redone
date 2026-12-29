# Chubby Cherub Redone (NES)

A gameplay and fairness overhaul of Chubby Cherub (USA) by RetchERezzed. It keeps the original stages, art, music, flight and food, but takes out the cheap deaths: hearts instead of one-hit deaths, platforms you can see in Hell, slower dog barks, food from every jewel and a real ending. It is easier, not easy.

**Status:** v1.0 released. Download the zip (IPS patch + readme.txt) from the [Releases page](https://github.com/RetchERez/Chubby-Cherub-Redone/releases). No ROM is included.

<p><img src="screenshots/v1.0/gameplay.gif" width="512"></p>

<p>
<img src="screenshots/v1.0/01_title.png" width="256"> <img src="screenshots/v1.0/02_stage1_hearts.png" width="256"> <img src="screenshots/v1.0/03_stage4_forest.png" width="256">
<img src="screenshots/v1.0/04_stage6_city.png" width="256"> <img src="screenshots/v1.0/05_heaven.png" width="256"> <img src="screenshots/v1.0/06_stop_sign.png" width="256">
<img src="screenshots/v1.0/07_window_dog.png" width="256"> <img src="screenshots/v1.0/08_stage9.png" width="256"> <img src="screenshots/v1.0/09_stage11.png" width="256">
<img src="screenshots/v1.0/10_hell_original.png" width="256"> <img src="screenshots/v1.0/11_hell_redone.png" width="256"> <img src="screenshots/v1.0/12_jewel_sparkle.png" width="256">
<img src="screenshots/v1.0/13_jewel_food.png" width="256">
</p>

Hell in the original (platforms invisible) and in Redone; a Stage 12 jewel spot sparkling, then the food its jewel gives.

## Features

- **Hearts are health:** start with 3; an enemy or bark costs one heart, then 2 seconds of flashing invincibility
- **Score extra lives become hearts,** up to 5
- **Out of hearts:** the game's own GAME OVER screen, then you continue from the start of the same stage with 3 hearts; score goes back to 0
- **Hell platforms you can see:** brick ledges on exactly the original landing spots; same layout, collision and no-flying rule, and dying in Hell is still a free retry
- **Dog barks fly at half speed** and still reach as far
- **A dog hit by GAU is harmless** while it falls away
- **Window dogs get a grace time:** a dog jumping out of an end-of-stage window cannot hurt you or bark for about 1.4 seconds (the hop out plus about 0.65 seconds after landing)
- **STOP sign sections:** walking does not drain power while the screen is stopped; flying still does
- **Stages 10-12 jewels:** the hidden jewel spots sparkle, and every jewel gives food (7 of them gave none)
- **Flight:** drains 8 per frame (was 9) and works down to a slightly lower meter; about 22 seconds from a full meter, was 19; walking drain is unchanged
- **GAU:** 8 shots per lollipop (was 4, still 9 at most); shots go farther
- **Real ending:** clearing Stage 12 shows a victory screen and goes back to the title instead of looping to Stage 1

## Controls (unchanged)

| Button | Action |
|---|---|
| B | Jump; in the air, fly |
| A | GAU; at a burglar, throw the bone |
| Down + B | Drop through a ledge |
| Start | Pause |

## Patching

Apply `Chubby Cherub Redone v1.0.ips` to your own Chubby Cherub (USA) ROM. The patch does not touch the header, so it works on both headered versions.

| ROM | CRC32 | SHA-256 |
|---|---|---|
| Source, NES 2.0 header (No-Intro) | 0DE9E456 | bc6b2a20465549cadccc598130fcbba0ad2d0ec48d8070a20b69ed36df0ba897 |
| Source, iNES 1.0 header | 90F12AC8 | 4283bdf7efdac14d5c940716d791f8a2de1bce3291c17c1b650a80097bc1bc3b |
| Source, no header | 77833016 | 21a7f7a5a043ddc2017cd97b4088156b0d728271455966ab6748a79eddd3410e |
| Patched, NES 2.0 header | 605D8D35 | d5d73fd719ec60a0ae6ee2a5c109d0b1c06489b097c56cb904dbad075671575e |
| Patched, iNES 1.0 header | FD4543AB | 1b45309180c528ffc959d4cf290e35377d1aaa2ba2f6c1a07164ebe8474f95bc |
| Patched, no header | 1A375975 | d67bcb7103cae9351ab58abaee94c79162a2aeab2d7e44004c57de728c94d18e |

## Known issues

- Tested in Mesen 2 with scripted runs of every stage, Hell, the jewels, the windows and the ending; a full hand-played run of all 12 stages has not been done yet
- Two-player mode is untested with hearts
- Dogs stand still while their bark is in the air (as in the original); slower barks mean they stand still a little longer
- Because barks are slower, Hell's enemies move a little differently from the original; the room itself is the same
- Which window hides your friend is still random, as in the original

## More

- [Changelog](docs/CHANGELOG.md)
- [Technical notes](docs/TECHNICAL.md): every changed byte, routine and RAM address
- [Test report](docs/TESTING.md)
- Build from source: `python tools/build.py OUT.nes` with your own ROM in `rom/` (see the technical notes)

Chubby Cherub is a trademark of its owners. This is an unofficial fan patch; no ROM is distributed.

---

<p align="center"><i>To my Mom</i></p>

---

Unofficial fan project. Ownership, reuse and warranty: [legal notice](LEGAL.md)
