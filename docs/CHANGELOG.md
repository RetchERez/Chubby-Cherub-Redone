# Changelog

## v1.0 (2026-12-07)

First public release, rebuilt from the clean USA ROM. Earlier internal builds (v1.0 to v2.0, made before the ROM was traced) are replaced; none of their byte edits were carried over unchecked.

- Hearts as health: start with 3, one heart per enemy or bark hit, 2 seconds of flashing invincibility; the last heart is a normal death
- Score extra lives add a heart, up to 5
- Out of hearts: GAME OVER screen, then continue from the start of the same stage with 3 hearts and score 0
- Touching an enemy or bark during hit invincibility no longer cuts it to 24 frames (vanilla rule); the P item's invincibility works as in the original
- Ready screen shows the same number of hearts as the HUD
- Hell: metatiles $58 (one-way ledge) and $77 (solid block) drawn as brick in palette 3; collision unchanged (the v2.0 collision edits were wrong and are not used)
- Dog barks at half speed with the same reach
- Dogs hit by GAU stop hurting at once
- Window dogs: about 1.4 s of no contact and no barking after they appear
- STOP sections: no walking drain while the screen is locked
- Stages 10-12: jewel spots drawn with the sparkle tile; 7 jewels that gave no food now give 4 pieces
- Flight drain 9 to 8 per frame, flight cutoff $18 to $16
- GAU per lollipop 4 to 8, GAU shot lifetime $1A to $22
- Stage 12 clear: victory screen, then the title
