# -*- coding: utf-8 -*-
"""第二轮：分组、共享 target、容器子 ID 表。"""
import sys, struct, collections
sys.path.insert(0, 'E:/Pianoteq 9 analysis')
from ptqdis import read, IB, MD

IDX_VA, OFF_VA, N_IDS, N_OFF = 0x1405EF9B0, 0x1405EF688, 322, 202
idx = struct.unpack('<%dB' % N_IDS, read(IDX_VA, N_IDS))
off = struct.unpack('<%dI' % N_OFF, read(OFF_VA, N_OFF * 4))

targets = {k: IB + off[idx[k - 1]] for k in range(1, N_IDS + 1)}

print('=== 共享 target（多 id 指向同一 case）===')
tc = collections.Counter(targets.values())
for tva, n in sorted(tc.items()):
    if n > 1:
        ids = sorted(k for k, v in targets.items() if v == tva)
        print('  0x%X  <- %d 个 id: %s' % (tva, n, ids))
print()

print('=== 有效 id 的连续区间 ===')
valid = sorted(k for k, v in targets.items() if v != 0x1405EF031)
runs = []
for k in valid:
    if runs and k == runs[-1][1] + 1:
        runs[-1][1] = k
    else:
        runs.append([k, k])
for a, b in runs:
    print('  %3d..%-3d  (%3d 个)' % (a, b, b - a + 1))
print('  有效合计: %d' % len(valid))
print()

print('=== 容器子 ID 跳跃表 ===')
SUBTABS = [
    (0x1405EFAF4, 8, 'tag 9  (id-0x11B = 283..290)'),
    (0x1405EFB14, 8, 'tag 10 (id-0x123 = 291..298)'),
]
for va, n, label in SUBTABS:
    vals = struct.unpack('<%dI' % n, read(va, n * 4))
    print('  %s  表 @ 0x%X' % (label, va))
    for k, v in enumerate(vals):
        print('     [%d] -> 0x%X' % (k, IB + v))
    print()

print('=== 各 tag 的 sub-id 判定常量汇总 ===')
for tag, base, n, note in [
    (9, 0x11B, 8, 'add ebp, 0xfffffee5 ; cmp ebp, 7'),
    (10, 0x123, 8, 'add ebp, 0xfffffedd ; cmp ebp, 7'),
    (11, 0x12B, 2, 'sub ebp, 0x12b ; je / cmp ebp, 1'),
    (12, 0xA3, 4, 'sub ecx, 0xa3 ; je / sub 1 / sub 1 / cmp ecx, 1'),
]:
    print('  tag %-2d  base=0x%X (%d)  n=%d  id %d..%d   [%s]'
          % (tag, base, base, n, base, base + n - 1, note))
print()
print('  tag 5   特殊 sub-id: 0x143 (323), 0x144 (324)')
print('  tag 6   特殊 sub-id: 0x11D (285) / 0x11E (286) / 0x11F (287)  +  0x1000+ 索引')
print('  tag 4/7/8  sub-id: 0x1000+ 索引')
