"""Log enemy spawns (slot goes inactive -> active) per stage: frame, slot, type, X, Y, state.
python tools/spawns.py ROM OUTDIR [--stages 0-11] [--frames 3600]
Diagnostic setup: $50 poked to the stage; $67 and power held so the bot walks the whole stage."""
import argparse, subprocess, sys, pathlib
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent
RAMS = ','.join(hex(0x400 + s * 0x18 + k) for s in range(8) for k in (0, 2, 3, 5, 6))


def run(rom, out, stage, frames):
    j = ';'.join('%d-%d:b' % (f, f + 25) for f in range(450, frames, 110))
    a = ';'.join('%d-%d:a' % (f, f + 2) for f in range(430, frames, 37))
    d = out / ('s%02d' % stage)
    subprocess.run([sys.executable, '-I', str(HERE / 'run.py'), rom, str(d), '--frames', str(frames),
                    '--poke', '120:50=%02X' % stage, '--hold', '67=10;2B=40;60=09',
                    '--input', '100-105:start;200-205:start;400-%d:right;%s;%s' % (frames, j, a),
                    '--ram', RAMS + ',0x5A,0x59,0x5B'], capture_output=True, timeout=900)
    rows = [l.split() for l in open(d / 'ram.tsv')]
    ev = []
    for s in range(8):
        prev = 0
        for r in rows[300:]:
            st = int(r[1 + s * 5], 16)
            if st & 0x80 and not prev & 0x80:
                c = r[1 + s * 5:6 + s * 5]
                ev.append((int(r[0]), s, c[4], c[1] + c[2][1], c[3], c[0], r[41], r[43]))
            prev = st
    return stage, sorted(ev)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('rom'); ap.add_argument('out')
    ap.add_argument('--stages', default='0-11'); ap.add_argument('--frames', type=int, default=3600)
    a = ap.parse_args()
    lo, hi = map(int, a.stages.split('-'))
    out = pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        for stage, ev in ex.map(lambda s: run(a.rom, out, s, a.frames), range(lo, hi + 1)):
            print('stage %d' % (stage + 1))
            for e in ev:
                print('  f%5d slot%d type %s Xlo/scr %s Y %s st %s screen %s lock %s' % e)
