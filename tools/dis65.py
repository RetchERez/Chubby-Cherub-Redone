"""6502 disassembler for Chubby Cherub (NROM-256). Usage: python tools/dis.py ROM START [END|+COUNT]
CPU $8000-$FFFF = file offset +$10. Addresses in hex."""
import sys

OPS = {}
def _d(mn, mode, codes):
    for c in codes.split():
        OPS[int(c, 16)] = (mn, mode)
# mode: imp acc imm zp zpx zpy abs abx aby ind izx izy rel
for mn, tab in {
    'ADC': '69imm 65zp 75zpx 6Dabs 7Dabx 79aby 61izx 71izy', 'AND': '29imm 25zp 35zpx 2Dabs 3Dabx 39aby 21izx 31izy',
    'ASL': '0Aacc 06zp 16zpx 0Eabs 1Eabx', 'BIT': '24zp 2Cabs', 'CMP': 'C9imm C5zp D5zpx CDabs DDabx D9aby C1izx D1izy',
    'CPX': 'E0imm E4zp ECabs', 'CPY': 'C0imm C4zp CCabs', 'DEC': 'C6zp D6zpx CEabs DEabx',
    'EOR': '49imm 45zp 55zpx 4Dabs 5Dabx 59aby 41izx 51izy', 'INC': 'E6zp F6zpx EEabs FEabx',
    'JMP': '4Cabs 6Cind', 'JSR': '20abs', 'LDA': 'A9imm A5zp B5zpx ADabs BDabx B9aby A1izx B1izy',
    'LDX': 'A2imm A6zp B6zpy AEabs BEaby', 'LDY': 'A0imm A4zp B4zpx ACabs BCabx', 'LSR': '4Aacc 46zp 56zpx 4Eabs 5Eabx',
    'ORA': '09imm 05zp 15zpx 0Dabs 1Dabx 19aby 01izx 11izy', 'ROL': '2Aacc 26zp 36zpx 2Eabs 3Eabx',
    'ROR': '6Aacc 66zp 76zpx 6Eabs 7Eabx', 'SBC': 'E9imm E5zp F5zpx EDabs FDabx F9aby E1izx F1izy',
    'STA': '85zp 95zpx 8Dabs 9Dabx 99aby 81izx 91izy', 'STX': '86zp 96zpy 8Eabs', 'STY': '84zp 94zpx 8Cabs',
}.items():
    for t in tab.split():
        OPS[int(t[:2], 16)] = (mn, t[2:])
for mn, c in {'BPL': '10', 'BMI': '30', 'BVC': '50', 'BVS': '70', 'BCC': '90', 'BCS': 'B0', 'BNE': 'D0', 'BEQ': 'F0'}.items():
    OPS[int(c, 16)] = (mn, 'rel')
for mn, c in {'BRK': '00', 'CLC': '18', 'CLD': 'D8', 'CLI': '58', 'CLV': 'B8', 'DEX': 'CA', 'DEY': '88', 'INX': 'E8',
              'INY': 'C8', 'NOP': 'EA', 'PHA': '48', 'PHP': '08', 'PLA': '68', 'PLP': '28', 'RTI': '40', 'RTS': '60',
              'SEC': '38', 'SED': 'F8', 'SEI': '78', 'TAX': 'AA', 'TAY': 'A8', 'TSX': 'BA', 'TXA': '8A', 'TXS': '9A', 'TYA': '98'}.items():
    OPS[int(c, 16)] = (mn, 'imp')
LEN = {'imp': 1, 'acc': 1, 'imm': 2, 'zp': 2, 'zpx': 2, 'zpy': 2, 'izx': 2, 'izy': 2, 'rel': 2, 'abs': 3, 'abx': 3, 'aby': 3, 'ind': 3}
FMT = {'imp': '', 'acc': 'A', 'imm': '#${:02X}', 'zp': '${:02X}', 'zpx': '${:02X},X', 'zpy': '${:02X},Y', 'izx': '(${:02X},X)',
       'izy': '(${:02X}),Y', 'abs': '${:04X}', 'abx': '${:04X},X', 'aby': '${:04X},Y', 'ind': '(${:04X})'}


def cpu(rom, a):
    return rom[a - 0x8000 + 0x10]


def ins(rom, pc):
    op = cpu(rom, pc)
    if op not in OPS:
        return 1, '.db ${:02X}'.format(op), None
    mn, mode = OPS[op]
    n = LEN[mode]
    if n == 1:
        return 1, (mn + ' ' + FMT[mode]).strip(), None
    if n == 2:
        v = cpu(rom, pc + 1)
        if mode == 'rel':
            t = (pc + 2 + (v - 256 if v >= 128 else v)) & 0xFFFF
            return 2, '{} ${:04X}'.format(mn, t), t
        return 2, mn + ' ' + FMT[mode].format(v), None
    v = cpu(rom, pc + 1) | cpu(rom, pc + 2) << 8
    return 3, mn + ' ' + FMT[mode].format(v), v


def dis(rom, start, end):
    pc = start
    out = []
    while pc < end and pc <= 0xFFFF:
        n, t, _ = ins(rom, pc)
        b = ' '.join('%02X' % cpu(rom, pc + k) for k in range(n) if pc + k <= 0xFFFF)
        out.append('%04X  %-9s %s' % (pc, b, t))
        pc += n
    return out


if __name__ == '__main__':
    rom = open(sys.argv[1], 'rb').read()
    s = int(sys.argv[2], 16)
    e = sys.argv[3] if len(sys.argv) > 3 else '+40'
    if e.startswith('+'):
        cnt = int(e[1:])
        pc = s; lines = []
        while len(lines) < cnt:
            n, t, _ = ins(rom, pc)
            lines += dis(rom, pc, pc + n); pc += n
        print('\n'.join(lines))
    else:
        print('\n'.join(dis(rom, s, int(e, 16))))
