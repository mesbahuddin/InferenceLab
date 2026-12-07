"""Makes the GSQ-RCO IQ3_XXS file loadable by Strata 0.2.26: rewrites the expert down projections that are stored in a
2-bit i-quant (IQ2_XXS / IQ2_XS / IQ2_S: layers 1, 2, 3, 12, 28, 35) as Q8_0, which the engine has down kernels for
(engine/src/kernels/cuda/iq_kernels.cu, STRATA_D_FMTS). Every other tensor, and the whole header apart from those six
types and the data offsets, is copied byte for byte.

Q8_0 (8.5 bpw, a scale per 32 values) holds the 2-bit values almost exactly; the largest error is printed per tensor.

Writes models/qwen4/GSQ-RCO-IQ3_XXS-q8down/ (part 1 new, part 2 a hard link to the same n-gram table).
Usage: <strata python> -I gsq_q8down.py
"""
import os
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LAB / "downloads/strata-0.2.26/src/engine/third_party/strata-gguf-py"))
import numpy as np  # noqa: E402
from gguf import GGMLQuantizationType as T, GGML_QUANT_SIZES, quants  # noqa: E402

SRC_DIR = LAB / "models/qwen4/GSQ-RCO-IQ3_XXS"
DST_DIR = LAB / "models/qwen4/GSQ-RCO-IQ3_XXS-q8down"
NAME = "Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-{}-of-00002.gguf"
CONVERT = {T.IQ2_XXS, T.IQ2_XS, T.IQ2_S}
SIZES = {0: 1, 1: 1, 2: 2, 3: 2, 4: 4, 5: 4, 6: 4, 7: 1, 10: 8, 11: 8, 12: 8}


def nbytes(t, dims):
    blk, size = GGML_QUANT_SIZES[T(t)]
    n = int(np.prod(dims))
    assert n % blk == 0
    return n // blk * size


def main():
    src = SRC_DIR / NAME.format("00001")
    f = open(src, "rb")
    rd = lambda fmt: struct.unpack("<" + fmt, f.read(struct.calcsize("<" + fmt)))[0]
    rs = lambda: f.read(rd("Q")).decode("utf-8")
    assert f.read(4) == b"GGUF"
    version, nt, nkv = rd("I"), rd("Q"), rd("Q")
    align = 32

    def skip(t):
        if t == 8:
            f.seek(rd("Q"), 1)
        elif t == 9:
            et, n = rd("I"), rd("Q")
            for _ in range(n):
                skip(et)
        else:
            f.seek(SIZES[t], 1)
    kv_start = f.tell()
    for _ in range(nkv):
        k = rs()
        t = rd("I")
        if k == "general.alignment":
            align = rd("I")
        else:
            skip(t)
    kv_bytes_end = f.tell()
    infos = []
    for _ in range(nt):
        name = rs()
        dims = [rd("Q") for _ in range(rd("I"))]
        t, off = rd("I"), rd("Q")
        infos.append([name, dims, t, off])
    data0 = -(-f.tell() // align) * align

    # the new header
    out_infos, pos = [], 0
    for name, dims, t, off in infos:
        nt_ = T.Q8_0 if T(t) in CONVERT and ".ffn_down_exps." in name else t     # gate/up IQ2_* have kernels
        pos = -(-pos // align) * align
        out_infos.append((name, dims, int(nt_), pos))
        pos += nbytes(nt_, dims)
    hdr = bytearray(b"GGUF" + struct.pack("<IQQ", version, nt, nkv))
    f.seek(kv_start)
    hdr += f.read(kv_bytes_end - kv_start)
    for name, dims, t, off in out_infos:
        b = name.encode("utf-8")
        hdr += struct.pack("<Q", len(b)) + b + struct.pack("<I", len(dims)) + struct.pack(f"<{len(dims)}Q", *dims)
        hdr += struct.pack("<IQ", t, off)
    hdr += b"\0" * (-len(hdr) % align)

    DST_DIR.mkdir(parents=True, exist_ok=True)
    dst = DST_DIR / NAME.format("00001")
    tmp = dst.with_suffix(".partial")
    with open(tmp, "wb") as o:
        o.write(hdr)
        base = len(hdr)
        for (name, dims, t, off), (_, _, nt_, noff) in zip(infos, out_infos):
            o.write(b"\0" * (base + noff - o.tell()))
            f.seek(data0 + off)
            if nt_ == t:
                left = nbytes(t, dims)
                while left:
                    chunk = f.read(min(left, 1 << 26))
                    o.write(chunk)
                    left -= len(chunk)
                continue
            # per expert: dims = [n_ff (row length), n_embd (rows), n_expert]
            row_in, rows, n_exp = nbytes(t, dims[:1]), dims[1], dims[2]
            worst = 0.0
            for e in range(n_exp):
                raw = np.frombuffer(f.read(row_in * rows), dtype=np.uint8).reshape(rows, row_in)
                w = quants.dequantize(raw, T(t))
                q = quants.quantize(w, T.Q8_0)
                back = quants.dequantize(q, T.Q8_0)
                worst = max(worst, float(np.max(np.abs(back - w)) / (np.max(np.abs(w)) or 1)))
                o.write(q.tobytes())
            print(f"{name}: {T(t).name} -> Q8_0, {n_exp} experts, largest error {worst:.2e} of the tensor's max |w|",
                  flush=True)
    os.replace(tmp, dst)
    link = DST_DIR / NAME.format("00002")
    if not link.exists():
        os.link(SRC_DIR / NAME.format("00002"), link)
    print("wrote", dst, dst.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
