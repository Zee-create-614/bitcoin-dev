#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-2-Clause
"""Serialize synthetic witnesses to calculate sizes; no signature implementation.

All keys/signatures below are placeholders. No result is a valid signed Bitcoin
transaction, cryptographic test vector, execution benchmark, or address to fund.
Run from any directory: python analysis/cost_model.py
"""

from pathlib import Path
import csv
import hashlib

ROOT = Path(__file__).resolve().parents[1]
KEY_TAG = b"Bitcoin/StatelessPQ/MLDSA87/Key/v0"


def compact_size(n):
    if not 0 <= n < 2**64:
        raise ValueError("CompactSize range")
    if n < 253:
        return bytes([n])
    if n <= 0xffff:
        return b"\xfd" + n.to_bytes(2, "little")
    if n <= 0xffffffff:
        return b"\xfe" + n.to_bytes(4, "little")
    return b"\xff" + n.to_bytes(8, "little")


def tagged512(tag, value):
    h = hashlib.sha512(tag).digest()
    return hashlib.sha512(h + h + value).digest()


def stack(items):
    return compact_size(len(items)) + b"".join(compact_size(len(x)) + x for x in items)


def policy(m, identifiers):
    n = len(identifiers)
    if not 1 <= m <= n <= 16:
        raise ValueError("threshold bounds")
    if any(len(k) != 64 for k in identifiers):
        raise ValueError("identifier length")
    if identifiers != sorted(set(identifiers)):
        raise ValueError("identifier order or duplicate")
    return bytes([0, m, n]) + b"".join(identifiers)


def witness(m, n, pk_size, sig_size, committed):
    keys = [bytes([i + 1]) * pk_size for i in range(n)]
    sig = b"\xa5" * sig_size
    if committed:
        pairs = sorted((tagged512(KEY_TAG, k), k) for k in keys)
        pol = policy(m, [identifier for identifier, _ in pairs])
        items = [pol]
        for i in range(m):
            items.extend((bytes([i]), pairs[i][1], sig))
    else:
        # Counterfactual full-key-list comparison, not an alternative accepted
        # by the v0.2 candidate's witness interpreter.
        pol = bytes([0, m, n]) + b"".join(keys)
        items = [pol]
        for i in range(m):
            items.extend((bytes([i]), sig))
    return stack(items), len(pol)


def transaction(witness_bytes):
    version = (2).to_bytes(4, "little")
    txin = b"\x00" * 32 + b"\x00" * 4 + b"\x00" + b"\xfd\xff\xff\xff"
    # Both output scripts are 34 bytes. These bytes are serialization fixtures.
    script = b"\x51\x20" + b"\x00" * 32
    outputs = b"".join(value.to_bytes(8, "little") + compact_size(len(script)) + script
                       for value in (1000, 2000))
    body = b"\x01" + txin + b"\x02" + outputs
    locktime = b"\x00" * 4
    stripped = version + body + locktime
    total = version + b"\x00\x01" + body + witness_bytes + locktime
    weight = len(stripped) * 3 + len(total)
    return len(stripped), len(total), weight, (weight + 3) // 4


def row(label, suite, m, n, pk_size, sig_size, committed=False, explicit=None):
    if explicit is None:
        wit, pol_size = witness(m, n, pk_size, sig_size, committed)
    else:
        wit, pol_size = explicit, 0
    base, total, weight, vbytes = transaction(wit)
    baseline = 154 if (m, n) == (1, 1) else 206 if (m, n) == (2, 3) else None
    return {
        "profile": label, "suite": suite, "m": m, "n": n,
        "public_key_bytes": pk_size, "signature_bytes": sig_size,
        "policy_bytes": pol_size, "input_witness_bytes": len(wit),
        "stripped_tx_bytes": base, "total_tx_bytes": total,
        "weight_units": weight, "vbytes": vbytes,
        "fee_at_1_sat_per_vb": vbytes, "fee_at_10_sat_per_vb": 10 * vbytes,
        "fee_at_50_sat_per_vb": 50 * vbytes,
        "ratio_to_matching_taproot": "" if baseline is None else f"{vbytes / baseline:.6f}",
        "evidence": "synthetic_serialization_only",
    }


def make_rows():
    rows = [row("taproot_key_path", "BIP340", 1, 1, 32, 64,
                explicit=stack([b"\xa5" * 64])),
            row("taproot_script_2_of_3", "BIP340", 2, 3, 32, 64,
                explicit=stack([b"\xa5" * 64, b"\xa5" * 64, b"",
                                b"\x00" * 104, b"\x00" * 33]))]
    for suite, pk, sig in (("SLH-DSA-SHA2-128s", 32, 7856),
                           ("ML-DSA-65", 1952, 3309),
                           ("ML-DSA-87", 2592, 4627),
                           ("SLH-DSA-SHA2-192s", 48, 16224),
                           ("SLH-DSA-SHA2-256s", 64, 29792)):
        for m, n in ((1, 1), (2, 3)):
            rows.append(row("full_key_comparison", suite, m, n, pk, sig))
    for m, n in ((1, 1), (2, 3), (3, 5), (16, 16)):
        rows.append(row("v0.2_candidate_key_commitments", "ML-DSA-87", m, n,
                        2592, 4627, committed=True))
    return rows


def check(rows):
    # Boundary vectors exercise actual CompactSize encodings, including the
    # policy-size transition at four 64-byte identifiers.
    assert compact_size(252).hex() == "fc"
    assert compact_size(253).hex() == "fdfd00"
    assert compact_size(65535).hex() == "fdffff"
    assert compact_size(65536).hex() == "fe00000100"
    expected = {
        ("taproot_key_path", "BIP340", 1, 1): (66, 616, 154),
        ("taproot_script_2_of_3", "BIP340", 2, 3): (271, 821, 206),
        ("full_key_comparison", "SLH-DSA-SHA2-128s", 1, 1): (7898, 8448, 2112),
        ("full_key_comparison", "SLH-DSA-SHA2-128s", 2, 3): (15823, 16373, 4094),
        ("v0.2_candidate_key_commitments", "ML-DSA-87", 1, 1): (7296, 7846, 1962),
        ("v0.2_candidate_key_commitments", "ML-DSA-87", 2, 3): (14651, 15201, 3801),
    }
    for r in rows:
        k = (r["profile"], r["suite"], r["m"], r["n"])
        assert r["stripped_tx_bytes"] == 137
        if k in expected:
            assert (r["input_witness_bytes"], r["weight_units"], r["vbytes"]) == expected[k], k
        if r["profile"] == "v0.2_candidate_key_commitments":
            n, m = r["n"], r["m"]
            # Independently written length equation, checked against actual
            # serialization; candidate signatures/keys have 3-byte prefixes.
            p = 3 + 64*n
            p_prefix = 1 if p < 253 else 3
            direct = 1 + p_prefix + p + m*(2 + 3 + 2592 + 3 + 4627)
            assert direct == r["input_witness_bytes"]
    a, b = b"\x01"*64, b"\x02"*64
    for m, ids in ((0, [a]), (2, [a]), (1, [a, a]), (1, [b, a]), (1, [b"x"])):
        try:
            policy(m, ids)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid synthetic policy accepted")


def main():
    rows = make_rows()
    check(rows)
    path = ROOT / "data" / "transaction-costs.csv"
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Checked CompactSize boundaries, known size fixtures, policy rejection cases, and {len(rows)} size rows.")
    print("No cryptographic signing, verification, performance, or consensus tests were run.")
    for r in rows:
        print(f"{r['profile']} | {r['suite']} | {r['m']}-of-{r['n']} | {r['vbytes']} vB")


if __name__ == "__main__":
    main()
