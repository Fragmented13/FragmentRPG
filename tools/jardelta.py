#!/usr/bin/env python3
"""jardelta.py make <old.jar> <new.jar> <out.delta>    what the new jar has that the old one has not, by its entries' own packed bytes
   jardelta.py apply <old.jar> <delta> <out.jar>       the new jar again, byte for byte; prints both sha256
A new build of 40 MB differs from the last in a few MB: only those go over the bridge to his PC."""
import hashlib, json, struct, sys, zipfile, zlib


def spans(path):
    """entry -> (offset of its packed bytes, their length), and the file's bytes"""
    raw = open(path, 'rb').read()
    out = {}
    with zipfile.ZipFile(path) as z:
        for i in z.infolist():
            n, x = struct.unpack('<HH', raw[i.header_offset + 26:i.header_offset + 30])
            out[i.filename] = (i.header_offset + 30 + n + x, i.compress_size)
    return raw, out


def make(old, new, out):
    a, sa = spans(old)
    b, sb = spans(new)
    have = {}
    for name, (o, n) in sa.items():
        if n > 64: have.setdefault(hashlib.sha256(a[o:o + n]).digest(), (o, n))
    ops, lit, at = [], bytearray(), 0
    for name, (o, n) in sorted(sb.items(), key=lambda kv: kv[1][0]):
        hit = have.get(hashlib.sha256(b[o:o + n]).digest()) if n > 64 else None
        if not hit: continue
        if o > at:
            ops.append(['l', o - at]); lit += b[at:o]
        ops.append(['c', hit[0], n]); at = o + n
    ops.append(['l', len(b) - at]); lit += b[at:]
    head = json.dumps({'old': hashlib.sha256(a).hexdigest(), 'new': hashlib.sha256(b).hexdigest(), 'ops': ops}).encode()
    body = zlib.compress(head, 9)
    pack = zlib.compress(bytes(lit), 6)
    with open(out, 'wb') as f: f.write(struct.pack('<II', len(body), len(pack)) + body + pack)
    print('new', hashlib.sha256(b).hexdigest(), 'delta', 8 + len(body) + len(pack), 'of', len(b))


def apply(old, delta, out):
    a = open(old, 'rb').read()
    d = open(delta, 'rb').read()
    n, m = struct.unpack('<II', d[:8])
    h = json.loads(zlib.decompress(d[8:8 + n]))
    lit = zlib.decompress(d[8 + n:8 + n + m])
    assert hashlib.sha256(a).hexdigest() == h['old'], 'not the jar this was made from'
    b, at = bytearray(), 0
    for op in h['ops']:
        if op[0] == 'c': b += a[op[1]:op[1] + op[2]]
        else:
            b += lit[at:at + op[1]]; at += op[1]
    s = hashlib.sha256(b).hexdigest()
    print(s, 'as it should be' if s == h['new'] else 'WRONG, wanted ' + h['new'])
    if s == h['new']: open(out, 'wb').write(b)


{'make': make, 'apply': apply}[sys.argv[1]](*sys.argv[2:])
