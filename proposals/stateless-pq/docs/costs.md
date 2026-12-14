<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Reproducible transaction-size and fee analysis

Version 0.2.0 · 2026-12-14

## What was measured

[analysis/cost_model.py](../analysis/cost_model.py) serializes **synthetic placeholder data** into witness and transaction byte strings. It checks their lengths, weight and virtual size against separately stated fixtures and equations. It generates [transaction-costs.csv](../data/transaction-costs.csv).

These are serialization calculations. The placeholders are not valid keys/signatures for spending, and no cryptographic signing, verification, consensus, runtime or hardware benchmark was run. The alternative full-key formats are comparison models, not additional valid modes of the candidate.

Run from the proposal directory with Python 3's standard library:

```
python analysis/cost_model.py
```

The script writes the CSV and reports its checks. It uses no network, wallet connection, secret material or external Python package.

## Common assumptions

Every row uses one input and two outputs, each with a 34-byte scriptPubKey. No annex or selectable sighash flag is included. The stripped transaction is 137 bytes: version 4, input count 1, input 41, output count 1, two 43-byte outputs, and locktime 4.

Let W be the serialized input witness, including its stack-item count and every item's CompactSize length. Marker and flag add another two witness bytes:

```
weight = 4 * 137 + 2 + W = 550 + W
vsize  = ceil(weight / 4)
fee    = vsize * fee_rate_in_satoshis_per_vbyte
```

Ordinary [BIP 141 weighting](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki) is retained. The model changes neither block capacity nor the discount. Output script byte contents do not affect these lengths. Placeholder scripts must not be used as addresses.

The current single-key comparison uses a 64-byte [BIP 340](https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki) key-path signature. The 2-of-3 comparison is a specified Taproot CHECKSIGADD script-path example: two 64-byte signatures, an empty placeholder, a 104-byte script and a 33-byte control block. Other tree depths and sighash choices have other costs.

## Size results

| Model | Policy | Witness bytes | Total bytes | Weight | vB |
| --- | --- | ---: | ---: | ---: | ---: |
| Taproot key path | 1-of-1 | 66 | 205 | 616 | 154 |
| Taproot script example | 2-of-3 | 271 | 410 | 821 | 206 |
| Original SLH-128s full keys | 1-of-1 | 7,898 | 8,037 | 8,448 | 2,112 |
| Original SLH-128s full keys | 2-of-3 | 15,823 | 15,962 | 16,373 | 4,094 |
| ML-DSA-87 full keys | 1-of-1 | 7,231 | 7,370 | 7,781 | 1,946 |
| ML-DSA-87 full keys | 2-of-3 | 17,047 | 17,186 | 17,597 | 4,400 |
| **Candidate ML-DSA-87 key commitments** | **1-of-1** | **7,296** | **7,435** | **7,846** | **1,962** |
| **Candidate ML-DSA-87 key commitments** | **2-of-3** | **14,651** | **14,790** | **15,201** | **3,801** |
| Candidate ML-DSA-87 key commitments | 3-of-5 | 22,008 | 22,147 | 22,558 | 5,640 |
| Candidate ML-DSA-87 key commitments | 16-of-16 | 116,663 | 116,802 | 117,213 | 29,304 |

The CSV additionally includes ML-DSA-65 and SLH-DSA-192s/256s full-key comparisons. Primitive sizes come from [FIPS 204 Table 2](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.204.pdf) and [FIPS 205 Table 2](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.205.pdf). These algorithms have different assumptions and security targets.

## Deriving the candidate witness length

Let C(x) be the byte length of CompactSize(x), and P = 3 + 64*n. The stack has 1 + 3*m items. Each selected participant contributes:

- One-byte index plus its one-byte length: 2 bytes.
- 2,592-byte public key plus a three-byte length: 2,595 bytes.
- 4,627-byte signature plus a three-byte length: 4,630 bytes.

Thus:

```
W = C(1 + 3*m) + C(P) + P + 7227*m
```

For 1-of-1, P=67 and W=1+1+67+7227=7296. For 2-of-3, P=195 and W=1+1+195+14454=14651. At n=4, policy length crosses the 252-byte CompactSize threshold; the model checks this framing boundary rather than assuming one-byte lengths everywhere.

The commitment variant costs 16 additional vB in the single-key example and saves 599 vB in 2-of-3 relative to a full-key ML-DSA-87 policy. When every participant signs, transmitting their commitments adds overhead; there is no universal size win. Its purpose is to reduce data for nonsigning participants while retaining the full policy.

## Fee-rate examples

| Example | At 1 sat/vB | At 10 sat/vB | At 50 sat/vB |
| --- | ---: | ---: | ---: |
| Taproot single key | 154 sat | 1,540 sat | 7,700 sat |
| Candidate single key | 1,962 sat | 19,620 sat | 98,100 sat |
| Taproot 2-of-3 example | 206 sat | 2,060 sat | 10,300 sat |
| Candidate 2-of-3 | 3,801 sat | 38,010 sat | 190,050 sat |

These are chosen fee scenarios, not live fee estimates or predictions. Relative to the specified Taproot examples, the candidate costs 12.7403x and 18.4515x at equal fee rates. Compared with the original draft it saves 150 and 293 vB respectively. No dollar-denominated price assumption is used.

For economic viability, wallets need a future-spend estimate based on policy and fee scenarios, not only the fee to create an output. Dust relay policy is not a guarantee that an output will be economical to spend. Batching and consolidation require separate input/output-distribution models; these examples do not demonstrate network-wide migration capacity.

## Bounds and tests performed

The candidate's largest policy is 1,027 bytes, with 49 witness items and 116,663 witness bytes at 16-of-16. Every required check consumes at least 7,227 witness bytes for selected items and a distinct 64-byte policy identifier. A loose block-weight bound is floor(4,000,000 / 7,291) = 548 checks, before all other overhead. It is not a throughput promise or safe CPU budget.

The executed script checks CompactSize boundary encodings, known single-key and multisig size fixtures, threshold/ordering/duplicate/identifier-length rejection in its small synthetic-policy serializer, and every candidate row against a separate length equation. A separate AI-assisted review recalculated all 16 CSV rows. These checks support byte accounting only.

The following remain unmeasured: worst-case verification and hashing time, signing latency, RAM/stack use, physical attack resistance, mempool DoS behavior, consensus acceptance, cross-vendor recovery, and mixed-block propagation. No block-work constant may be justified solely by this size table. [Required evidence](review.md).
