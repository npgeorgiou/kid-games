"""Reads a binary FBX file into {name: nodes}, each node (name, properties, children). Needs numpy."""
import struct, zlib
import numpy as np

def parse(path):
    d = path.read_bytes(); big = struct.unpack_from('<I', d, 23)[0] >= 7500
    def node(o):
        end, n, _ = struct.unpack_from('<QQQ' if big else '<III', d, o); o += 24 if big else 12
        length = d[o]; name = d[o+1:o+1+length].decode(); o += 1 + length
        if end == 0: return None, o
        props = []
        for _ in range(n):
            t = chr(d[o]); o += 1
            if t in 'YCIFDL':
                f = '<' + {'Y': 'h', 'C': '?', 'I': 'i', 'F': 'f', 'D': 'd', 'L': 'q'}[t]; props.append(struct.unpack_from(f, d, o)[0]); o += struct.calcsize(f)
            elif t in 'SR':
                k = struct.unpack_from('<I', d, o)[0]; o += 4; b = d[o:o+k]; o += k; props.append(b.decode('latin1') if t == 'S' else b)
            else:
                count, packed, k = struct.unpack_from('<III', d, o); o += 12; b = d[o:o+k]; o += k
                if packed: b = zlib.decompress(b)
                props.append(np.array(struct.unpack('<%d%s' % (count, {'f': 'f', 'd': 'd', 'l': 'q', 'i': 'i', 'b': '?'}[t]), b)))
        kids = []
        while o < end:
            kid, o = node(o)
            if kid: kids.append(kid)
        return (name, props, kids), end
    o, top = 27, {}
    while True:
        k, o = node(o)
        if not k: return top
        top[k[0]] = k[2]
