"""Which tensors differ between two GGUF files with the same tensor list (here: UD-IQ4_XS part 1 of 4 Dec and of
7 Dec, Unsloth's "Official Qwen4 MTP update"). Compares the metadata keys, each tensor's type and shape, and a
SHA-256 of each tensor's bytes.

Usage: python -I compare_shards.py <old.gguf> <new.gguf>
"""
import hashlib
import struct
import sys

SIZES = {0: 1, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 1, 10: 8, 11: 8, 12: 8}


def read_gguf(path):
    f = open(path, "rb")
    rd = lambda fmt: struct.unpack("<" + fmt, f.read(struct.calcsize("<" + fmt)))[0]
    rs = lambda: f.read(rd("Q")).decode("utf-8", "replace")
    assert f.read(4) == b"GGUF"
    _, nt, nkv = rd("I"), rd("Q"), rd("Q")
    align, kv = 32, {}

    def val(t):
        if t == 8:
            return rs()
        if t == 9:
            et, n = rd("I"), rd("Q")
            items = [val(et) for _ in range(n)]
            return ("array", et, n, hashlib.sha256(repr(items).encode()).hexdigest()[:16])
        return f.read(SIZES[t])
    for _ in range(nkv):
        k, t = rs(), rd("I")
        v = val(t)
        kv[k] = v
        if k == "general.alignment":
            align = struct.unpack("<I", v)[0]
    infos = []
    for _ in range(nt):
        name = rs()
        dims = tuple(rd("Q") for _ in range(rd("I")))
        infos.append((name, dims, rd("I"), rd("Q")))
    data0 = -(-f.tell() // align) * align
    ends = sorted(o for *_, o in infos)[1:] + [None]
    order = sorted(infos, key=lambda i: i[3])
    size = f.seek(0, 2)
    out = {}
    for (name, dims, t, off), nxt in zip(order, [o[3] for o in order[1:]] + [size - data0]):
        f.seek(data0 + off)
        h, left = hashlib.sha256(), nxt - off
        while left:
            chunk = f.read(min(left, 1 << 24))
            h.update(chunk)
            left -= len(chunk)
        out[name] = (dims, t, h.hexdigest())
    return kv, out


old_kv, old = read_gguf(sys.argv[1])
new_kv, new = read_gguf(sys.argv[2])
print(f"tensors: {len(old)} old, {len(new)} new")
print("metadata keys that differ:", sorted(k for k in set(old_kv) | set(new_kv) if old_kv.get(k) != new_kv.get(k)) or "none")
only = sorted(set(old) ^ set(new))
print("tensors in one file only:", only or "none")
diff = sorted(n for n in set(old) & set(new) if old[n] != new[n])
print(f"tensors whose bytes differ: {len(diff)}")
for n in diff:
    print(f"  {n}  type {old[n][1]}->{new[n][1]}  shape {old[n][0]}{'' if old[n][0] == new[n][0] else ' -> ' + str(new[n][0])}")
blocks = sorted({n.split('.')[1] for n in diff if n.startswith('blk.')}, key=int)
print("blocks touched:", blocks or "none", "| non-block tensors touched:", [n for n in diff if not n.startswith("blk.")] or "none")
