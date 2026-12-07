# -*- coding: utf-8 -*-
"""Pianoteq 9 静态反汇编辅助工具（只读，不执行目标二进制）。

用法:
  python dis.py <start_va> <length_or_count> [--count N] [--bytes N]
  python dis.py --table <index_va> <n> <size>        # 读索引/偏移表
  python dis.py --dump <va> <nbytes>                # 原始字节
"""
import sys, io, struct
import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_64

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

PE = pefile.PE(r'D:/Pianoteq 9/Pianoteq 9.exe', fast_load=True)
IB = PE.OPTIONAL_HEADER.ImageBase
MD = Cs(CS_ARCH_X86, CS_MODE_64)
MD.detail = True

_sections = [(s.Name.rstrip(b'\0').decode(), s.VirtualAddress, s.Misc_VirtualSize,
              s.PointerToRawData, s.SizeOfRawData) for s in PE.sections]


def va2off(va):
    rva = va - IB
    for name, vaddr, vsize, praw, sraw in _sections:
        if vaddr <= rva < vaddr + max(vsize, sraw):
            return praw + (rva - vaddr)
    return None


def read(va, n):
    off = va2off(va)
    if off is None:
        return None
    with open(r'D:/Pianoteq 9/Pianoteq 9.exe', 'rb') as f:
        f.seek(off)
        return f.read(n)


def disasm(va, nbytes=None, count=None, show_bytes=False):
    data = read(va, nbytes if nbytes else 512)
    if data is None:
        print('!! 无法读取 %x' % va)
        return
    out = 0
    for i in MD.disasm(data, va):
        if count and out >= count:
            break
        b = ' '.join('%02x' % c for c in i.bytes)
        print('%016x  %-28s %-8s %s' % (i.address, b[:28], i.mnemonic, i.op_str))
        out += 1
        if not count and i.address - va >= (nbytes or 512) - 16:
            break


def table(va, n, size, signed=False):
    data = read(va, n * size)
    if data is None:
        print('!! 无法读取 %x' % va)
        return
    fmt = {1: 'B', 2: 'H', 4: 'I', 8: 'Q'}[size]
    vals = struct.unpack('<%d%s' % (n, fmt), data)
    for k, v in enumerate(vals):
        print('  [%3d] %d  0x%x' % (k, v, v))


def dump(va, n):
    data = read(va, n)
    if data is None:
        print('!! 无法读取 %x' % va)
        return
    for k in range(0, n, 16):
        chunk = data[k:k + 16]
        print('%016x  %-48s  %s' % (va + k, ' '.join('%02x' % c for c in chunk),
                                     ''.join(chr(c) if 32 <= c < 127 else '.' for c in chunk)))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == '--table':
        table(int(a[1], 16), int(a[2]), int(a[3]))
    elif a[0] == '--dump':
        dump(int(a[1], 16), int(a[2]))
    else:
        va = int(a[0], 16)
        if '--count' in a:
            disasm(va, 4096, count=int(a[a.index('--count') + 1]))
        elif '--bytes' in a:
            disasm(va, nbytes=int(a[a.index('--bytes') + 1]))
        else:
            disasm(va, nbytes=int(a[1]) if len(a) > 1 else 256)
