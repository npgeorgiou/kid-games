"""Reads a mesh from a .blend file (uncompressed, 64-bit little endian, Blender 4): the file blocks, the SDNA that
describes their structs, then the mesh's positions and faces. Standard technique: walk the blocks, decode structs by SDNA."""
import struct
class Blend:
    def __init__(s, path):
        d = s.d = open(path, 'rb').read(); assert d[:7] == b'BLENDER'
        s.ptr = 8 if d[7:8] == b'-' else 4; s.le = d[8:9] == b'v'; assert s.ptr == 8 and s.le
        s.blocks = []; o = 12
        while True:
            code = d[o:o+4]; size, = struct.unpack_from('<i', d, o+4); old, = struct.unpack_from('<Q', d, o+8); sdna, count = struct.unpack_from('<ii', d, o+16)
            o += 24; s.blocks.append((code, size, old, sdna, count, o)); o += size
            if code == b'ENDB': break
        s.byaddr = {b[2]: b for b in s.blocks}
        dna = next(b for b in s.blocks if b[0] == b'DNA1'); p = dna[5]; A = lambda q: dna[5] + ((q - dna[5] + 3) & ~3)
        def names(at, tag):
            assert d[at:at+4] == tag, (d[at:at+4], tag); n, = struct.unpack_from('<i', d, at+4); at += 8; out = []
            for _ in range(n): e = d.index(b'\0', at); out.append(d[at:e].decode()); at = e + 1
            return out, at
        s.names, p = names(p+4, b'NAME'); p = A(p)
        s.types, p = names(p, b'TYPE'); p = A(p)
        assert d[p:p+4] == b'TLEN'; s.tlen = struct.unpack_from('<%dh' % len(s.types), d, p+4); p += 4 + 2*len(s.types); p = A(p)
        assert d[p:p+4] == b'STRC'; n, = struct.unpack_from('<i', d, p+4); p += 8; s.structs = []
        for _ in range(n):
            t, nf = struct.unpack_from('<hh', d, p); p += 4; f = []
            for _ in range(nf): ft, fn = struct.unpack_from('<hh', d, p); p += 4; f.append((s.types[ft], s.names[fn]))
            s.structs.append((s.types[t], f))
        s.sidx = {name: i for i, (name, _) in enumerate(s.structs)}
    def size(s, tname, fname):
        base = fname.split('[')[0]
        if fname.startswith('*') or fname.startswith('(*'): n = s.ptr
        else: n = s.tlen[s.types.index(tname)]
        for part in fname.split('[')[1:]: n *= int(part.split(']')[0])
        return n
    def layout(s, sname):
        off = 0; out = {}
        for t, f in s.structs[s.sidx[sname]][1]:
            out[f.lstrip('*').split('[')[0].replace('(','').replace(')','')] = (off, t, f); off += s.size(t, f)
        return out, off
    def read(s, sname, at):
        lay, _ = s.layout(sname); out = {}
        for k, (off, t, f) in lay.items():
            a = at + off
            if f.startswith('*') or f.startswith('(*'): out[k] = struct.unpack_from('<Q', s.d, a)[0]
            elif t == 'int' and '[' not in f: out[k] = struct.unpack_from('<i', s.d, a)[0]
            elif t == 'short' and '[' not in f: out[k] = struct.unpack_from('<h', s.d, a)[0]
            elif t == 'float' and '[' not in f: out[k] = struct.unpack_from('<f', s.d, a)[0]
            elif t == 'float': out[k] = struct.unpack_from('<%df' % (s.size(t,f)//4), s.d, a)
            elif t == 'char' and '[' in f: out[k] = s.d[a:a+s.size(t,f)].split(b'\0')[0]
            else: out[k] = (a, t, f)
        return out
    def block(s, addr): return s.byaddr[addr]

def layers(b, cd):   # a CustomData struct -> [(type, name, data address)]
    c = b.read('CustomData', cd[0]); out = []
    if not c['layers']: return out
    blk = b.block(c['layers']); _, sz = b.layout('CustomDataLayer')
    for i in range(c['totlayer']):
        l = b.read('CustomDataLayer', blk[5] + i*sz); out.append((l['type'], l['name'].decode(), l['data']))
    return out

def mesh(path):   # the first mesh's vertex positions (as stored: this model is y up, z forward) and faces (vertex indices)
    b = Blend(path); me = next(x for x in b.blocks if x[0] == b'ME\0\0'); m = b.read('Mesh', me[5])
    v = {n: a for _, n, a in layers(b, m['vdata'])}; c = {n: a for _, n, a in layers(b, m['ldata'])}
    pos = struct.unpack_from('<%df' % (3 * m['totvert']), b.d, b.block(v['position'])[5])
    corner = struct.unpack_from('<%di' % m['totloop'], b.d, b.block(c['.corner_vert'])[5])
    off = struct.unpack_from('<%di' % (m['totpoly'] + 1), b.d, b.block(m['poly_offset_indices'])[5])
    return [pos[i:i + 3] for i in range(0, len(pos), 3)], [corner[off[i]:off[i + 1]] for i in range(m['totpoly'])]
