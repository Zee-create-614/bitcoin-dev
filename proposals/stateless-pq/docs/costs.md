<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Calculated transaction costs

This appendix calculates the serialized sizes of the candidate in the [discussion draft](../bip-stateless-hash-signature-outputs.md). These are arithmetic results from the specified encodings, not measured signing performance, cryptographic tests, interoperability results, or a security audit. The machine-readable results are in [transaction-costs.csv](../data/transaction-costs.csv).

The candidate uses the unchanged SLH-DSA-SHA2-128s signature size of **7,856 bytes** and public-key size of **32 bytes** from FIPS 205 [1]. Its signatures receive the ordinary witness weight treatment in BIP 141 [2]. No additional witness discount or increase in block capacity is assumed.

## Comparison assumptions

Every transaction has one input and two outputs. Each output has a **34-byte scriptPubKey**: a one-byte witness-version opcode, a one-byte push opcode, and a 32-byte program. The output's complete serialization is 43 bytes, including value and length prefix. A "34-byte output" in this appendix never means the complete serialized output or a 34-byte program payload.

All inputs are native witness spends with empty scriptSig. There is no annex. Input and output counts fit in one-byte CompactSize encodings. All CompactSize encodings are minimal. No other inputs, outputs, or witness items are omitted from the transaction-size totals.

The baselines are:

- **P2TR key path:** one 64-byte BIP 340 signature, using the BIP 341 default sighash encoding without an appended sighash byte [3,4].
- **P2TR 2-of-3:** a BIP 342 CHECKSIGADD threshold script of 104 bytes, a 33-byte control block for a depth-zero script path, two 64-byte default-sighash signatures, and one empty signature slot [4,5]. The script has three 32-byte public-key pushes, three signature opcodes, and a threshold comparison. No extra witness item is assumed.

The candidate's selected witness version remains unassigned. Any future valid `OP_W PUSH32 <32 bytes>` allocation has the same size used here. Candidate signatures do not append a sighash byte. Its policy, indices, and witness item counts are exactly those in the draft.

The comparisons matching authorization thresholds are candidate **1-of-1 versus P2TR key path**, and candidate **2-of-3 versus P2TR 2-of-3**. Comparing 16-of-16 with either baseline is only a size reference; it does not compare equivalent authorization policies. Size similarity or difference also does not imply equivalent cryptographic security.

## Base transaction size

| Field | Bytes |
| --- | ---: |
| Version | 4 |
| Input count | 1 |
| Outpoint | 36 |
| Empty scriptSig length | 1 |
| scriptSig | 0 |
| Sequence | 4 |
| Output count | 1 |
| First output: value + length + scriptPubKey | 8 + 1 + 34 = 43 |
| Second output: value + length + scriptPubKey | 8 + 1 + 34 = 43 |
| Locktime | 4 |
| **Stripped transaction size** | **137** |

The base weight is `4 * 137 = 548` weight units (WU). Marker and flag contribute another two witness bytes per transaction; they are not part of stripped size.

## Candidate witness formula

Let `C(x)` denote the number of bytes required to serialize the integer `x` using CompactSize:

| Integer range | C(x) |
| --- | ---: |
| 0 through 252 | 1 |
| 253 through 65,535 | 3 |
| 65,536 through 4,294,967,295 | 5 |
| Larger valid uint64 values | 9 |

The policy payload length is `P(n) = 3 + 32*n`. A threshold `m` produces exactly `1 + 2*m` witness items: the policy followed by `m` index/signature pairs.

Each pair occupies:

| Item | Serialization | Bytes |
| --- | --- | ---: |
| Index | One-byte length + one-byte index | 2 |
| Signature | Three-byte length + 7,856-byte signature | 7,859 |
| **Pair** | | **7,861** |

The exact serialized witness size for one candidate input, excluding the transaction marker/flag, is:

```text
Winput(m,n) = C(1 + 2*m)
            + C(3 + 32*n) + 3 + 32*n
            + 7861*m
```

For `1 <= m <= n <= 16`, this simplifies to:

```text
Winput(m,n) = 5 + 32*n + 7861*m    when n <= 7
Winput(m,n) = 7 + 32*n + 7861*m    when n >= 8
```

At `n = 8`, the policy grows to 259 bytes, so its length prefix grows from one to three bytes. The witness item count remains one byte even at `m = 16`, when it is 33 items.

For these one-input, two-output transactions:

```text
Wtransaction = 2 + Winput
TotalBytes   = 137 + Wtransaction
Weight       = 4*137 + Wtransaction
Vsize        = ceil(Weight / 4)
```

For the P2TR key-path baseline, input witness size is `1 + (1 + 64) = 66` bytes. For the P2TR 2-of-3 baseline it is:

```text
1                         witness-item count
+ 2*(1 + 64)              two signatures
+ (1 + 0)                 one empty signature slot
+ (1 + 104)               script
+ (1 + 33)                control block
= 271 bytes
```

## Calculated transaction sizes

The "total witness bytes" column includes marker/flag. Input witness size does not.

| Spend | Base bytes | Input witness bytes | Total witness bytes | Total serialized bytes | Weight (WU) | Vsize (vB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| P2TR key path | 137 | 66 | 68 | 205 | 616 | 154 |
| P2TR 2-of-3 CHECKSIGADD | 137 | 271 | 273 | 410 | 821 | 206 |
| Candidate 1-of-1 | 137 | 7,898 | 7,900 | 8,037 | 8,448 | 2,112 |
| Candidate 2-of-3 | 137 | 15,823 | 15,825 | 15,962 | 16,373 | 4,094 |
| Candidate 16-of-16 | 137 | 126,295 | 126,297 | 126,434 | 126,845 | 31,712 |

These figures establish a substantial byte cost for the candidate. They do not justify describing this candidate as a fee reduction.

## Ratios and illustrative fees

At the same integer fee rate, the relevant fee ratio is the ratio of **ceiling vsize**, not the unrounded weight ratio. Ratios below are rounded to six decimal places.

| Candidate | Vsize ratio to P2TR key path | Vsize ratio to P2TR 2-of-3 |
| --- | ---: | ---: |
| 1-of-1 | 13.714286 | 10.252427 |
| 2-of-3 | 26.584416 | 19.873786 |
| 16-of-16 | 205.922078 | 153.941748 |

For matching threshold comparisons, the candidate 1-of-1 has **13.714286 times** the key-path fee, and the candidate 2-of-3 has **19.873786 times** the present 2-of-3 fee under these assumptions. Their corresponding weight ratios are `8448/616 = 13.714286` and `16373/821 = 19.942753`. Ceiling vsize explains the latter difference.

The examples below use `fee = vsize * rate`. They are not predictions of future fee markets or relay acceptance. All amounts are satoshis; no exchange rate is assumed.

| Spend | At 1 sat/vB | At 10 sat/vB | At 50 sat/vB |
| --- | ---: | ---: | ---: |
| P2TR key path | 154 | 1,540 | 7,700 |
| P2TR 2-of-3 | 206 | 2,060 | 10,300 |
| Candidate 1-of-1 | 2,112 | 21,120 | 105,600 |
| Candidate 2-of-3 | 4,094 | 40,940 | 204,700 |
| Candidate 16-of-16 | 31,712 | 317,120 | 1,585,600 |

## Structural bound on authorization checks

Under the existing 4,000,000-WU block-weight limit [2], counting only each serialized signature and its index gives the loose bound:

```text
floor(4000000 / 7861) = 508 checks
```

The candidate's distinct, increasing indices and `n >= m` allow a stronger bound. Every signature check in an input requires a distinct 32-byte public key in that input's revealed policy. Public keys are not shared between serialized input witnesses. Therefore, each check accounts for at least `7861 + 32 = 7893` witness weight units, before counting policy headers, witness framing, base bytes, or any other block data:

```text
floor(4000000 / 7893) = 506 checks
```

Thus **no valid block can contain more than 506 candidate authorization checks under these encodings and weight rules**. This is an upper bound, not a claim that a block containing 506 checks is achievable, nor a network throughput estimate.

To illustrate how little room that bound leaves, 31 candidate inputs of 16-of-16 plus one input of 10-of-10 would contain 506 signatures. Their input-only weight, including each input's 41 stripped bytes and complete witness, is:

```text
31 * (4*41 + 126295) + (4*41 + 78937) = 3999330 WU
```

Only 670 WU would remain for block header, coinbase, transaction wrappers, marker/flag, outputs, and all other required data. This illustration deliberately does not assert those remaining requirements fit. Actual attainable capacity requires a separate complete-block calculation.

The byte bound does **not** establish acceptable CPU or memory consumption. Before any deployment, worst-case verification, malformed-input handling, repeated mempool work, block validation, caching, and resource charging must be measured and specified. The draft's explicit verification-work budget remains unresolved.

## References

1. [NIST FIPS 205: Stateless Hash-Based Digital Signature Standard](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.205.pdf), including the SHA2-128s parameter set and key/signature sizes.
2. [BIP 141: Segregated Witness](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki), witness serialization, block weight, and transaction weight.
3. [BIP 340: Schnorr Signatures for secp256k1](https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki), 64-byte signature encoding.
4. [BIP 341: Taproot](https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki), key-path and script-path witnesses, control blocks, and default sighash encoding.
5. [BIP 342: Validation of Taproot Scripts](https://github.com/bitcoin/bips/blob/master/bip-0342.mediawiki), CHECKSIGADD and empty signature behavior.
6. [Local discussion draft](../bip-stateless-hash-signature-outputs.md), candidate policy and witness encodings.

## Copyright

Licensed under [BSD-2-Clause](../LICENSE).
