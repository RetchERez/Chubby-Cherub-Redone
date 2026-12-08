"""Tiny two-pass 6502 assembler for patch routines.
asm(origin, src) -> bytes. Syntax: one instruction per line, 'label:' lines, ';' comments,
'.db $01,$02' / '.text "ABC"' (game font: 0-9 = $00-$09, A-Z = $0A-$23, space = $33, '-' = $24, '.' = $25, '!' = $2E).
Operands: #$xx  $xx  $xxxx  $xxxx,X  $xx,X  ($xx),Y  label  (branches take labels or $xxxx).
Constants: NAME = $xx lines."""
import re
from dis65 import OPS, LEN

REV = {}
for op, (mn, mode) in OPS.items():
    REV[(mn, mode)] = op
BRANCH = {'BPL', 'BMI', 'BVC', 'BVS', 'BCC', 'BCS', 'BNE', 'BEQ'}


def font(s):
    out = []
    for ch in s:
        if ch.isdigit(): out.append(int(ch))
        elif 'A' <= ch <= 'Z': out.append(0x0A + ord(ch) - 65)
        elif ch == ' ': out.append(0x33)
        elif ch == '-': out.append(0x24)
        elif ch == '.': out.append(0x25)
        elif ch == '!': out.append(0x2E)
        else: raise ValueError('no font tile for %r' % ch)
    return out


def asm(origin, src, consts=None):
    consts = dict(consts or {})
    lines = []
    for raw in src.split('\n'):
        l = raw.split(';')[0].strip()
        if not l: continue
        m = re.match(r'^(\w+)\s*=\s*(.+)$', l)
        if m:
            consts[m.group(1)] = m.group(2).strip(); continue
        lines.append(l)

    def val(t, labels):
        t = t.strip()
        if t in consts: t = consts[t]
        if t in labels: return labels[t]
        if t.startswith('$'): return int(t[1:], 16)
        if t.startswith('<') or t.startswith('>'):
            v = val(t[1:], labels)
            return (v & 0xFF) if t[0] == '<' else (v >> 8)
        return int(t)

    def encode(l, pc, labels, final):
        if l.startswith('.db'):
            return bytes(val(x, labels) & 0xFF for x in l[3:].split(','))
        if l.startswith('.text'):
            return bytes(font(re.search(r'"(.*)"', l).group(1)))
        parts = l.split(None, 1)
        mn = parts[0].upper(); arg = parts[1].strip() if len(parts) > 1 else ''
        if mn in BRANCH:
            t = val(arg, labels) if (final or arg not in consts and not re.match(r'^[A-Za-z_]\w*$', arg)) else pc
            d = t - (pc + 2)
            if final and not -128 <= d <= 127: raise ValueError('branch out of range: ' + l)
            return bytes([REV[(mn, 'rel')], d & 0xFF])
        if arg == '': return bytes([REV[(mn, 'imp')]])
        if arg == 'A': return bytes([REV[(mn, 'acc')]])
        if arg.startswith('#'):
            return bytes([REV[(mn, 'imm')], val(arg[1:], labels) & 0xFF])
        m = re.match(r'^\((.+)\),Y$', arg, re.I)
        if m: return bytes([REV[(mn, 'izy')], val(m.group(1), labels)])
        m = re.match(r'^\((.+)\)$', arg)
        if m:
            v = val(m.group(1), labels); return bytes([REV[(mn, 'ind')], v & 0xFF, v >> 8])
        idx = ''
        m = re.match(r'^(.+),([XY])$', arg, re.I)
        if m: arg, idx = m.group(1), m.group(2).upper()
        known = final or not re.match(r'^[A-Za-z_]\w*$', arg) or arg in consts
        v = val(arg, labels) if known else 0x1234
        zp = known and v < 0x100 and not arg.startswith('$0') or (known and arg.startswith('$') and len(arg) <= 3)
        if known and arg.startswith('$') and len(arg) > 3: zp = False
        for mode in ((('zp' + idx.lower()) if idx else 'zp',) if zp else ()) + ((('ab' + idx.lower()) if idx else 'abs'),):
            if (mn, mode) in REV:
                if mode.startswith('zp'): return bytes([REV[(mn, mode)], v & 0xFF])
                return bytes([REV[(mn, mode)], v & 0xFF, v >> 8])
        raise ValueError('cannot encode: ' + l)

    labels = {}
    for final in (False, True):
        pc = origin; out = bytearray()
        for l in lines:
            m = re.match(r'^(\w+):$', l)
            if m:
                labels[m.group(1)] = pc; continue
            b = encode(l, pc, labels, final)
            out += b; pc += len(b)
    return bytes(out), labels
