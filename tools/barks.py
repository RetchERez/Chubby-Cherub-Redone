"""Measure enemy projectile (bark/throw) intervals per enemy type on every stage.
python tools/barks.py ROM OUTDIR [--stages 0-11] [--frames 2400]
Diagnostic setup: $50 poked to the stage before it loads; $67 held (player cannot be hit) so runs are comparable.
Prints per type: shots fired and mean gap between shot starts for one enemy slot."""
import argparse, subprocess, sys, pathlib, statistics
from concurrent.futures import ThreadPoolExecutor

HERE = pathlib.Path(__file__).resolve().parent
RAMS = ','.join(hex(0x400 + s * 0x18 + k) for s in range(8) for k in (0, 6, 0xD))


def run(rom, out, stage, frames):
    b = ';'.join('%d-%d:b' % (f, f + 20) for f in range(420, frames, 90))
    inp = '100-105:start;200-205:start;400-%d:right;%s' % (frames, b)
    d = out / ('s%02d' % stage)
    subprocess.run([sys.executable, '-I', str(HERE / 'run.py'), rom, str(d), '--frames', str(frames),
                    '--poke', '120:50=%02X' % stage, '--hold', '67=10', '--input', inp, '--ram', RAMS,
                    '--shots', '%d' % (frames // 2)], capture_output=True, timeout=600)
    rows = [l.split() for l in open(d / 'ram.tsv')]
    res = {}
    for s in range(8):
        prev = False; starts = []; ty = None
        for r in rows[300:]:
            st, t, pf = r[1 + s * 3:4 + s * 3]
            on = int(pf, 16) >= 0x80
            if on and not prev:
                starts.append(int(r[0])); ty = t
            prev = on
        if len(starts) > 2:
            res.setdefault(ty, []).extend(b - a for a, b in zip(starts, starts[1:]) if b - a < 400)
    return stage, res


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('rom'); ap.add_argument('out')
    ap.add_argument('--stages', default='0-11'); ap.add_argument('--frames', type=int, default=2400)
    a = ap.parse_args()
    lo, hi = map(int, a.stages.split('-'))
    out = pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        for stage, res in ex.map(lambda s: run(a.rom, out, s, a.frames), range(lo, hi + 1)):
            print('stage %2d' % (stage + 1), '  '.join('type %s: %d gaps mean %.1f' % (t, len(g), statistics.mean(g))
                                                  for t, g in sorted(res.items()) if g) or 'no shots')
