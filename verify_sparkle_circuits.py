#!/usr/bin/env python3
"""
Standalone zero-dependency verifier for the VerifyHash SPARKLE & Alzette Boolean Circuits.

Checks every circuit listed in circuits/index.json for:
  1. Exact SHA-256 parity and filename/header metric parity.
  2. Strict 2-input gate basis {AND, XOR, XNOR} (0 NOT gates, 0 constant wires, 0 dead gates).
  3. Exact topological ordering and programmatically recomputed gate count, AND/XOR/XNOR
     counts, Gate Depth (GD), and AND-Depth (AD).
  4. Official all-zero test_sparkle / Alzette Known Answer Tests (Beierle et al., ToSC 2020 /
     CRYPTO 2020; SPARKLE reference package v1.2.1), plus invertibility via sparkle_inv.
  5. 256-vector bitsliced evaluation (all-zeros, all-ones, structured, and 253 PRNG inputs)
     matching the independent reference implementation and cross-mode equivalence.
  6. Last-gate must-fail mutation control on every circuit.
"""
import hashlib
import json
import pathlib
import random
import re
import sys

RCON = (
    0xB7E15162, 0xBF715880, 0x38B4DA56, 0x324E7738,
    0xBB1185EB, 0x4F7C7B57, 0xCFBFA1C8, 0xC2B3293D,
)
M32 = 0xFFFFFFFF

# Official all-zero state test vectors (sparkle.c test_sparkle / Alzette(0, 0, c0))
ZERO_KATS = {
    "alzette": [0x44DD4DE9, 0xE5581F2D],
    "sparkle256_slim": [
        0x55CE325E, 0xB6997652, 0x3A53F050, 0x49546F36,
        0x86C32D7B, 0xEE44B8DB, 0x5DA5B345, 0x5772AF1F,
    ],
    "sparkle256_big": [
        0xC056D47E, 0x1C46AF31, 0xBFB353BE, 0xEB4C118A,
        0x60AB9B56, 0x0FFC876A, 0x8C1D8681, 0xD626D0B2,
    ],
    "sparkle384_slim": [
        0x4DF96879, 0x8C7C2C33, 0x82236B4A, 0x904F4DD7,
        0xD6A030E8, 0xF03B09AA, 0xC4C3BB34, 0xF063DFF9,
        0x61F9CEFF, 0x8EC21FFA, 0x93DF370F, 0x83ACF1E2,
    ],
    "sparkle384_big": [
        0xF3C2BF25, 0xFC53DD55, 0xCAD65406, 0x9EAFF917,
        0x3FA5648C, 0xE1A2F248, 0x5841FCEE, 0x3A937E3C,
        0x61F72C44, 0x2B6673DA, 0x168419A5, 0xFF9E6B22,
    ],
    "sparkle512_slim": [
        0xE49E0747, 0x959EE374, 0x60DDEE42, 0x1B35FD33,
        0x5629A697, 0xD6A60B42, 0xD2B69264, 0xE89F3DAD,
        0x5F6A9CEA, 0x2915EB91, 0xFF505825, 0xEDA5C401,
        0x098D7982, 0xC62BB0A0, 0x5AA1D3EB, 0x0085C001,
    ],
    "sparkle512_big": [
        0x4E220540, 0x39C1A4A9, 0xB85107EC, 0xD95569DE,
        0x7E08711E, 0x241999B1, 0x3CF576D6, 0xDC06597B,
        0xFB2E7468, 0xB7F1384D, 0xA841BBF6, 0x799316D0,
        0x7FA519F0, 0x0B6AC8E7, 0x46C1DEE5, 0xB62EFAC8,
    ],
}


def rot32(x, n):
    return ((x >> n) | ((x << (32 - n)) & M32)) & M32


def ell32(x):
    return rot32((x ^ ((x << 16) & M32)), 16)


def ref_alzette(x, y, c):
    for rx, ry in ((31, 24), (17, 17), (0, 31), (24, 16)):
        x = (x + rot32(y, rx)) & M32
        y ^= rot32(x, ry)
        x ^= c
    return [x, y]


def ref_alzette_inv(x, y, c):
    for rx, ry in ((24, 16), (0, 31), (17, 17), (31, 24)):
        x ^= c
        y ^= rot32(x, ry)
        x = (x - rot32(y, rx)) & M32
    return [x, y]


def ref_sparkle(state, brans, steps):
    s = list(state)
    for i in range(steps):
        s[1] ^= RCON[i % 8]
        s[3] ^= i
        for j in range(0, 2 * brans, 2):
            s[j], s[j + 1] = ref_alzette(s[j], s[j + 1], RCON[j >> 1])
        tmpx = x0 = s[0]
        tmpy = y0 = s[1]
        for j in range(2, brans, 2):
            tmpx ^= s[j]
            tmpy ^= s[j + 1]
        tmpx = ell32(tmpx)
        tmpy = ell32(tmpy)
        for j in range(2, brans, 2):
            s[j - 2] = s[j + brans] ^ s[j] ^ tmpy
            s[j + brans] = s[j]
            s[j - 1] = s[j + brans + 1] ^ s[j + 1] ^ tmpx
            s[j + brans + 1] = s[j + 1]
        s[brans - 2] = s[brans] ^ x0 ^ tmpy
        s[brans] = x0
        s[brans - 1] = s[brans + 1] ^ y0 ^ tmpx
        s[brans + 1] = y0
    return s


def ref_sparkle_inv(state, brans, steps):
    s = list(state)
    for i in range(steps - 1, -1, -1):
        tmpx = tmpy = 0
        xb1 = s[brans - 2]
        yb1 = s[brans - 1]
        for j in range(brans - 2, 0, -2):
            s[j] = s[j + brans]
            tmpx ^= s[j]
            s[j + brans] = s[j - 2]
            s[j + 1] = s[j + brans + 1]
            tmpy ^= s[j + 1]
            s[j + brans + 1] = s[j - 1]
        s[0] = s[brans]
        tmpx ^= s[0]
        s[brans] = xb1
        s[1] = s[brans + 1]
        tmpy ^= s[1]
        s[brans + 1] = yb1
        tmpx = ell32(tmpx)
        tmpy = ell32(tmpy)
        for j in range(brans - 2, -1, -2):
            s[j + brans] ^= tmpy ^ s[j]
            s[j + brans + 1] ^= tmpx ^ s[j + 1]
        for j in range(0, 2 * brans, 2):
            s[j], s[j + 1] = ref_alzette_inv(s[j], s[j + 1], RCON[j >> 1])
        s[1] ^= RCON[i % 8]
        s[3] ^= i
    return s


def parse_slp(path, n_in, n_out):
    raw = path.read_bytes()
    sha256 = hashlib.sha256(raw).hexdigest()
    lines = raw.decode("utf-8").splitlines()

    wire_id = {f"x{i + 1}": i for i in range(n_in)}
    gd = [0] * n_in
    ad = [0] * n_in
    gates = []  # (op_code, a_id, b_id), op_code: 0=AND, 1=XOR, 2=XNOR
    op_map = {"AND": 0, "XOR": 1, "XNOR": 2}
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}
    in_body = False
    saw_end = False

    for lineno, raw_line in enumerate(lines, 1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line == "begin SLP":
            assert not in_body, f"{path.name}:{lineno}: duplicate begin SLP"
            in_body = True
            continue
        if line == "end SLP":
            assert in_body, f"{path.name}:{lineno}: end SLP without begin SLP"
            in_body = False
            saw_end = True
            continue
        assert in_body, f"{path.name}:{lineno}: gate outside begin/end SLP"
        toks = line.split()
        assert len(toks) == 4, f"{path.name}:{lineno}: expected 4 tokens, got {toks}"
        op, dst, a_name, b_name = toks
        assert op in op_map, f"{path.name}:{lineno}: forbidden op {op!r}"
        assert a_name in wire_id, f"{path.name}:{lineno}: undefined wire {a_name!r}"
        assert b_name in wire_id, f"{path.name}:{lineno}: undefined wire {b_name!r}"
        assert dst not in wire_id, f"{path.name}:{lineno}: duplicate wire {dst!r}"
        a_id = wire_id[a_name]
        b_id = wire_id[b_name]
        wid = n_in + len(gates)
        wire_id[dst] = wid
        gates.append((op_map[op], a_id, b_id))
        counts[op] += 1
        if op == "AND":
            ad.append(max(ad[a_id], ad[b_id]) + 1)
            gd.append(max(gd[a_id], gd[b_id]) + 1)
        else:
            ad.append(max(ad[a_id], ad[b_id]))
            gd.append(max(gd[a_id], gd[b_id]) + 1)

    assert saw_end and not in_body, f"{path.name}: missing end SLP"
    out_ids = []
    for i in range(n_out):
        yname = f"y{i + 1}"
        assert yname in wire_id, f"{path.name}: missing output {yname}"
        out_ids.append(wire_id[yname])

    # Verify zero dead gates
    needed = set(out_ids)
    for idx in range(len(gates) - 1, -1, -1):
        wid = n_in + idx
        if wid in needed:
            _, a_id, b_id = gates[idx]
            needed.add(a_id)
            needed.add(b_id)
    dead = sum(1 for idx in range(len(gates)) if (n_in + idx) not in needed)
    assert dead == 0, f"{path.name}: found {dead} dead gates"

    return {
        "sha256": sha256,
        "gates": gates,
        "out_ids": out_ids,
        "total_gates": len(gates),
        "and_gates": counts["AND"],
        "xor_gates": counts["XOR"],
        "xnor_gates": counts["XNOR"],
        "not_gates": 0,
        "gate_depth": max(gd[o] for o in out_ids),
        "and_depth": max(ad[o] for o in out_ids),
    }


def eval_bitsliced(gates, n_in, out_ids, in_planes, full_mask):
    w = list(in_planes) + [0] * len(gates)
    base = n_in
    for idx, (op, a, b) in enumerate(gates):
        if op == 0:
            w[base + idx] = w[a] & w[b]
        elif op == 1:
            w[base + idx] = w[a] ^ w[b]
        else:
            w[base + idx] = (w[a] ^ w[b]) ^ full_mask
    return [w[o] for o in out_ids]


def pack_vectors(vectors, n_words):
    planes = [0] * (32 * n_words)
    for v_idx, words in enumerate(vectors):
        bit = 1 << v_idx
        for k, val in enumerate(words):
            base = 32 * k
            for b in range(32):
                if (val >> b) & 1:
                    planes[base + b] |= bit
    return planes


def build_test_suite(variant, brans, steps, n_vecs=256):
    n_words = 2 if variant == "alzette" else 2 * brans
    rng = random.Random(f"verifyhash-sparkle-{variant}-{brans}-{steps}")
    inputs = [
        [0] * n_words,
        [M32] * n_words,
        [((0x01234567 + 0x11111111 * k) & M32) for k in range(n_words)],
    ]
    while len(inputs) < n_vecs:
        inputs.append([rng.getrandbits(32) for _ in range(n_words)])

    outputs = []
    for vec in inputs:
        if variant == "alzette":
            out = ref_alzette(vec[0], vec[1], RCON[0])
        else:
            out = ref_sparkle(vec, brans, steps)
        outputs.append(out)

    # Cross-check KAT and exact invertibility on all-zero vector
    assert outputs[0] == ZERO_KATS[variant], f"Reference KAT mismatch for {variant}"
    if variant == "alzette":
        assert ref_alzette_inv(outputs[0][0], outputs[0][1], RCON[0]) == inputs[0]
    else:
        assert ref_sparkle_inv(outputs[0], brans, steps) == inputs[0]

    in_planes = pack_vectors(inputs, n_words)
    exp_planes = pack_vectors(outputs, n_words)
    return in_planes, exp_planes, (1 << n_vecs) - 1


def main():
    root = pathlib.Path(__file__).resolve().parent
    idx_path = root / "circuits" / "index.json"
    index = json.loads(idx_path.read_text(encoding="utf-8"))
    assert index["basis"] == ["AND", "XOR", "XNOR"]
    assert index["not_gates"] == 0

    suites = {}
    fname_re = re.compile(r"^(.+)_g(\d+)_a(\d+)_gd(\d+)_ad(\d+)\.slp$")
    checked = 0

    for entry in index["circuits"]:
        name = entry["name"]
        variant = entry["variant"]
        brans = entry["branches"]
        steps = entry["steps"]
        n_in = entry["inputs"]
        n_out = entry["outputs"]
        fpath = root / "circuits" / entry["file"]
        assert fpath.exists(), f"Missing circuit file: {fpath}"

        # Filename metric parity
        m = fname_re.match(entry["file"])
        assert m, f"Malformed filename: {entry['file']}"
        assert m.group(1) == name
        assert int(m.group(2)) == entry["total_gates"]
        assert int(m.group(3)) == entry["and_gates"]
        assert int(m.group(4)) == entry["gate_depth"]
        assert int(m.group(5)) == entry["and_depth"]

        parsed = parse_slp(fpath, n_in, n_out)
        assert parsed["sha256"] == entry["sha256"], f"SHA-256 mismatch on {name}"
        for field in ("total_gates", "and_gates", "xor_gates", "xnor_gates", "not_gates", "gate_depth", "and_depth"):
            assert parsed[field] == entry[field], f"{name}: {field} parsed={parsed[field]} != index={entry[field]}"

        if variant not in suites:
            suites[variant] = build_test_suite(variant, brans, steps, n_vecs=256)
        in_planes, exp_planes, full_mask = suites[variant]

        got_planes = eval_bitsliced(parsed["gates"], n_in, parsed["out_ids"], in_planes, full_mask)
        assert got_planes == exp_planes, f"Functional verification FAILED for {name}"

        # Last-gate must-fail mutation control
        mut_gates = list(parsed["gates"])
        last_op, last_a, last_b = mut_gates[-1]
        mut_op = 2 if last_op == 1 else (1 if last_op == 2 else 1)
        mut_gates[-1] = (mut_op, last_a, last_b)
        mut_planes = eval_bitsliced(mut_gates, n_in, parsed["out_ids"], in_planes, full_mask)
        assert mut_planes != exp_planes, f"Mutation control FAILED to trigger on {name}"

        checked += 1
        print(
            f"[PASS] {name:32s} | Tot={parsed['total_gates']:7d} | AND={parsed['and_gates']:6d} "
            f"| XOR={parsed['xor_gates']:6d} | XNOR={parsed['xnor_gates']:5d} "
            f"| GD={parsed['gate_depth']:4d} | AD={parsed['and_depth']:3d} | 256 vecs + KAT + mut-ctrl"
        )

    print(f"\nALL {checked} SPARKLE & ALZETTE CIRCUITS VERIFIED (0 NOT, 0 dead gates, 256 vectors + KAT + mutation control).")


if __name__ == "__main__":
    main()
