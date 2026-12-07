# -*- coding: utf-8 -*-
"""批量提取 FUN_1405edb00 的 322 case：索引表 0x1405EF9B0 / 偏移表 0x1405EF688。"""
import sys, io, struct, collections
sys.path.insert(0, 'E:/Pianoteq 9 analysis')
from ptqdis import read, IB, MD

IDX_VA = 0x1405EF9B0
OFF_VA = 0x1405EF688
N_IDS = 322
N_OFF = 202

idx = struct.unpack('<%dB' % N_IDS, read(IDX_VA, N_IDS))
off = struct.unpack('<%dI' % N_OFF, read(OFF_VA, N_OFF * 4))

# id k (1..322) -> index idx[k-1] -> target = IB + off[idx[k-1]]
targets = {}
for k in range(1, N_IDS + 1):
    i = idx[k - 1]
    if i >= N_OFF:
        print('!! id %d -> 索引 %d 越界' % (k, i))
        continue
    targets[k] = IB + off[i]

print('=== 表统计 ===')
print('  索引表 0x%X: %d B, 取值范围 %d..%d, 不同值 %d'
      % (IDX_VA, N_IDS, min(idx), max(idx), len(set(idx))))
print('  偏移表 0x%X: %d 项, 不同值 %d' % (OFF_VA, N_OFF, len(set(off))))
print('  id -> target: %d 个 id, %d 个不同 target' % (len(targets), len(set(targets.values()))))
tc = collections.Counter(targets.values())
print('  被多个 id 共享的 target 数: %d' % sum(1 for v in tc.values() if v > 1))
print()

# 对每个不同 target 提取 type code 与地址表达式
EXIT = {0x1405ef61f, 0x1405ef61c, 0x1405ee9bd, 0x1405ef664, 0x1405ef676}


def analyze(tva):
    data = read(tva, 512)
    if data is None:
        return None
    tcode = None
    expr = []
    n = 0
    for i in MD.disasm(data, tva):
        n += 1
        if n > 60:
            break
        m, o = i.mnemonic, i.op_str
        # type code
        if m == 'mov' and ('dword ptr [rbx + 8]' in o or 'dword ptr [rdx + 8]' in o):
            parts = o.split(',')
            imm = parts[-1].strip()
            try:
                tcode = int(imm, 16) if imm.startswith('0x') else int(imm)
            except ValueError:
                tcode = imm
        # 地址表达式
        if m == 'add' and o.startswith('rax, 0x'):
            expr.append('+0x%x' % int(o.split(',')[1].strip(), 16))
        elif m == 'add' and o.startswith('rax, '):
            expr.append('+%s' % o.split(',')[1].strip())
        elif m == 'lea' and '[' in o and 'rip' not in o:
            expr.append('lea %s' % o)
        elif m == 'imul' and '0x58' in o:
            expr.append('*0x58')
        elif m == 'imul' and '0x' in o:
            expr.append('imul %s' % o)
        elif m == 'mov' and o.startswith('qword ptr [rbx],') or (m == 'mov' and o.startswith('qword ptr [rdx],')):
            expr.append('=> %s' % o.split(',')[1].strip())
        if m == 'jmp' and i.address > tva:
            tgt = o.strip()
            try:
                tv = int(tgt, 16)
            except ValueError:
                tv = None
            if tv in EXIT:
                break
        if m == 'ret':
            break
    return tcode, expr


res = {}
for tva in sorted(set(targets.values())):
    res[tva] = analyze(tva)

# 按 type code 汇总
bytype = collections.defaultdict(list)
for k in sorted(targets):
    tva = targets[k]
    tcode, expr = res[tva]
    bytype[tcode].append((k, tva, ' '.join(expr)))

print('=== 按 type code 汇总 ===')
for tc_ in sorted(bytype, key=lambda x: (x is None, x if isinstance(x, int) else 999)):
    lst = bytype[tc_]
    ids = [x[0] for x in lst]
    print('  type %-6s : %3d 个 id   id 范围 %d..%d' % (tc_, len(ids), min(ids), max(ids)))
print()

print('=== 完整 case 表（id -> target, type, 地址表达式）===')
for k in sorted(targets):
    tva = targets[k]
    tcode, expr = res[tva]
    print('  id %3d  0x%X  type=%-5s  %s' % (k, tva, tcode, ' '.join(expr)[:90]))
