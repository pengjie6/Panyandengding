# -*- coding: utf-8 -*-
"""极简 FBX 二进制解析：只为了读材质名和 DiffuseColor。"""
import struct, sys

def read_props(buf, off, n):
    props = []
    for _ in range(n):
        t = chr(buf[off]); off += 1
        if t == 'Y': props.append(struct.unpack('<h', buf[off:off+2])[0]); off += 2
        elif t == 'C': props.append(bool(buf[off])); off += 1
        elif t == 'I': props.append(struct.unpack('<i', buf[off:off+4])[0]); off += 4
        elif t == 'F': props.append(struct.unpack('<f', buf[off:off+4])[0]); off += 4
        elif t == 'D': props.append(struct.unpack('<d', buf[off:off+8])[0]); off += 8
        elif t == 'L': props.append(struct.unpack('<q', buf[off:off+8])[0]); off += 8
        elif t in 'SR':
            ln = struct.unpack('<I', buf[off:off+4])[0]; off += 4
            props.append(buf[off:off+ln].decode('utf-8', 'replace')); off += ln
        elif t in 'fdlib':
            ln = struct.unpack('<I', buf[off:off+4])[0]; off += 4
            props.append(buf[off:off+ln]); off += ln
        else:
            raise ValueError('prop type %r at %d' % (t, off))
    return props, off

def parse_nodes(buf, start, end):
    nodes = []
    off = start
    while off < end - 13:
        eo, np_, pl, nl = struct.unpack('<IIIB', buf[off:off+13])
        if eo == 0:
            break
        name = buf[off+13:off+13+nl].decode('ascii', 'replace')
        props, _ = read_props(buf, off+13+nl, np_)
        if eo > off + 13 + nl + pl:
            kids = parse_nodes(buf, off+13+nl+pl, eo)
        else:
            kids = []
        nodes.append((name, props, kids))
        off = eo
    return nodes

def lin2srgb(c):
    return round((c*12.92 if c <= 0.0031308 else 1.055*c**(1/2.4)-0.055)*255)

def main(path):
    b = open(path, 'rb').read()
    root = parse_nodes(b, 27, len(b))
    mats = []
    def walk(ns):
        for name, props, kids in ns:
            if name == 'Material':
                d = {'name': props[0] if props else '?', 'color': None}
                for k, pr, kk in kids:
                    if k == 'Properties70':
                        for pn, pp, _ in kk:
                            if pn == 'P' and len(pp) >= 7 and pp[0] == 'DiffuseColor':
                                d['color'] = tuple(round(x, 4) for x in pp[-3:])
                mats.append(d)
            walk(kids)
    walk(root)
    for i, m in enumerate(mats):
        hexs = ''
        if m['color']:
            hexs = '#%02X%02X%02X' % tuple(lin2srgb(c) for c in m['color'])
        print('%2d  %-28s %-22s %s' % (i, m['name'], str(m['color']), hexs))

if __name__ == '__main__':
    main(sys.argv[1])
