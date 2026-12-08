"""Make the release: patched ROM (local only), IPS, checksums, zip with the IPS and readme.txt.
python tools/release.py
The IPS never touches the 16-byte header, so it applies to the USA ROM with either header (NES 2.0 or iNES 1.0)."""
import pathlib, zlib, hashlib, zipfile, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build import build, GROUPS

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAME = 'Chubby Cherub Redone v1.0'
OUT = ROOT / 'release'


def ips(src, dst):
    assert len(src) == len(dst)
    out = bytearray(b'PATCH')
    i = 0
    while i < len(src):
        if src[i] == dst[i]:
            i += 1; continue
        j = i
        while j < len(src) and j - i < 0xFFFF and (src[j] != dst[j] or (j + 1 < len(src) and src[j + 1] != dst[j + 1] and j + 1 - i < 0xFFFF)):
            j += 1
        assert i != 0x454F46
        out += i.to_bytes(3, 'big') + (j - i).to_bytes(2, 'big') + dst[i:j]
        i = j
    return bytes(out + b'EOF')


def apply_ips(src, patch):
    rom = bytearray(src); p = 5
    while patch[p:p + 3] != b'EOF':
        o = int.from_bytes(patch[p:p + 3], 'big'); n = int.from_bytes(patch[p + 3:p + 5], 'big'); p += 5
        if n == 0:
            rl = int.from_bytes(patch[p:p + 2], 'big'); rom[o:o + rl] = patch[p + 2:p + 3] * rl; p += 3
        else:
            rom[o:o + n] = patch[p:p + n]; p += n
    return bytes(rom)


def sums(b):
    return '%08X' % (zlib.crc32(b) & 0xFFFFFFFF), hashlib.sha256(b).hexdigest()


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    rom, log = build(list(GROUPS))
    user = (ROOT / 'rom' / 'Chubby Cherub (USA).nes').read_bytes()
    ines1 = (ROOT / 'rom' / 'clean_ines1.nes').read_bytes()
    final = user[:16] + rom[16:]
    patch = ips(user, final)
    assert apply_ips(user, patch) == final
    assert apply_ips(ines1, patch) == ines1[:16] + rom[16:]
    (OUT / (NAME + '.nes')).write_bytes(final)          # local test copy, never published
    (OUT / (NAME + '.ips')).write_bytes(patch)
    rows = [('Source, NES 2.0 header (No-Intro)', user), ('Source, iNES 1.0 header', ines1), ('Source, no header', user[16:]),
            ('Patched, NES 2.0 header', final), ('Patched, iNES 1.0 header', apply_ips(ines1, patch)), ('Patched, no header', final[16:])]
    text = '\n'.join('%-36s CRC32 %s  SHA-256 %s' % ((k,) + sums(v)) for k, v in rows)
    (OUT / 'checksums.txt').write_text(text + '\n')
    (OUT / 'patch_log.txt').write_text('\n'.join(log) + '\n')
    print(text)
    print('IPS', len(patch), 'bytes', sums(patch)[0])
    readme = ROOT / 'docs' / 'readme.txt'
    if readme.exists():
        z = OUT / ('Chubby_Cherub_Redone_v1.0.zip')
        with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
            zf.write(OUT / (NAME + '.ips'), NAME + '.ips')
            zf.write(readme, 'readme.txt')
        print('zip', z, z.stat().st_size)
