"""Smoke-test every stage: warp with $50 poke, walk/jump/fire for N frames, screenshot, check the game keeps running.
python tools/regress.py ROM OUTDIR [--frames 2400]"""
import argparse, subprocess, sys, pathlib
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent


def run(rom, out, stage, frames):
    b = ';'.join('%d-%d:b' % (f, f + 3) for f in range(420, frames, 9))
    a = ';'.join('%d-%d:a' % (f, f + 2) for f in range(430, frames, 45))
    d = out / ('s%02d' % stage)
    r = subprocess.run([sys.executable, '-I', str(HERE / 'run.py'), rom, str(d), '--frames', str(frames),
                        '--poke', '120:50=%02X' % stage, '--hold', '67=10;2B=40',
                        '--input', '100-105:start;200-205:start;400-%d:right;%s;%s' % (frames, b, a),
                        '--ram', '0x1D,0x50,0x5A,0x59,0x4F,0x2FF', '--shots', str(frames)], capture_output=True, timeout=900)
    rows = [l.split() for l in open(d / 'ram.tsv')] if (d / 'ram.tsv').exists() else []
    if not rows: return stage, 'NO RUN'
    fc = len(set(r[1] for r in rows[-120:]))
    last = rows[-1]
    return stage, 'done' if r.returncode == 0 else 'FAIL', 'frame counter values in last 120 frames %d' % fc, 'stage $50=%s screen %s.%s hearts %s 2FF %s' % tuple(last[2:7])


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('rom'); ap.add_argument('out'); ap.add_argument('--frames', type=int, default=2400)
    a = ap.parse_args(); out = pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        for res in ex.map(lambda s: run(a.rom, out, s, a.frames), range(12)):
            print('stage %2d' % (res[0] + 1), *res[1:])
