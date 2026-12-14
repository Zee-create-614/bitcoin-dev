<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Signature selection decision record

**Version 0.2.0 · 2026-12-14 · Preliminary research decision**

This record supports the [candidate authorization specification](../bip-stateless-pq-authorization.md). It separates published algorithm properties from this proposal's engineering judgments. No implementation, device benchmark, independent audit, or proof of the complete construction has been produced.

## Decision and reasons

**ML-DSA-87 is the primary candidate for further evaluation.** The required authorization is stateless, with no elliptic-curve alternative and no cheaper path that depends on preserving one-time signing state. The higher signature security target must be supported by adequate entropy, message binding, implementation security, and recovery behavior.

This choice balances three objectives: an established specification, a high standardized security category, and a feasible amount of transaction data. It is not a finding that ML-DSA is optimal for Bitcoin. Accepting lattice assumptions is a material decision; users prioritizing hash-based assumptions may reasonably prefer SLH-DSA despite its size. FIPS standardization also does not certify this surrounding Bitcoin design. See the [FIPS 204 publication and qualifications](https://csrc.nist.gov/pubs/fips/204/final).

SLH-DSA-SHA2-256s remains the main hash-based alternative. Combining it with ML-DSA-87 is considered separately below. Simply increasing the original draft's SLH parameter would improve its signature security target while substantially worsening its size cost.

## Evidence and byte comparison

These are algorithm-level sizes. The final column is calculated addition, not a transaction-size or runtime measurement.

| Scheme | Status checked on the record date | Claimed category | Public key, bytes | Signature, bytes | Key plus signature, bytes |
| --- | --- | ---: | ---: | ---: | ---: |
| ML-DSA-65 | FIPS 204 final | 3 | 1,952 | 3,309 | 5,261 |
| ML-DSA-87 | FIPS 204 final | 5 | 2,592 | 4,627 | 7,219 |
| SLH-DSA-SHA2-128s | FIPS 205 final | 1 | 32 | 7,856 | 7,888 |
| SLH-DSA-SHA2-192s | FIPS 205 final | 3 | 48 | 16,224 | 16,272 |
| SLH-DSA-SHA2-256s | FIPS 205 final | 5 | 64 | 29,792 | 29,856 |
| Stateless SHRINCS component | Bitcoin discussion draft; custom parameters | 1 | 48 | 5,777 | 5,825 |
| SLH-DSA-SHA2-256-24 | SP 800-230 initial public draft | 5 | 64 | 14,944 | 15,008 |
| Falcon-1024 reference variant | Selected; FN-DSA standard still in development | 5 | 1,793 | 1,280 | 3,073 |

Sources: [FIPS 204, Tables 1-2](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.204.pdf), [FIPS 205, Table 2](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.205.pdf), [SHRINCS specification](https://raw.githubusercontent.com/SHRINCS/shrincs-bip/main/SHRINCS.md), [SP 800-230 draft, Table 1](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-230.ipd.pdf), and the [Falcon authors' specification and performance table](https://falcon-sign.info/). Falcon's listed encoding must not be presented as finalized FN-DSA parameters. The SHRINCS key includes both component roots.

NIST categories describe reference attack-cost targets, including quantum attacks; they are not a promise of a single exact number of quantum security bits. Signature size alone omits public keys, policy data, validation work and recovery requirements. See [NIST's evaluation criteria](https://csrc.nist.gov/Projects/Post-Quantum-Cryptography/Post-Quantum-Cryptography-Standardization/Evaluation-Criteria/Security-%28Evaluation-Criteria%29).

## Multisig and the selected-key optimization

Lattice public keys are large enough to affect the architecture. With a policy that reveals every participant's key, 2-of-3 ML-DSA-87 needs `3 × 2592 + 2 × 4627 = 17,030` authorization bytes before framing. The analogous original SLH-128s construction needs `3 × 32 + 2 × 7856 = 15,808`. A single-key saving does not imply a multisig saving.

The revised candidate therefore commits to **64-byte SHA-512 hashes of participant public keys**, and reveals only the selected signing keys. For the same example, the key material becomes `3 × 64 + 2 × 2592 = 5,376` bytes. Adding signatures gives **14,630 bytes**, a calculated reduction of 2,400 bytes from the full-key ML-DSA baseline, before framing differences.

This is a bounded encoding optimization, not signature aggregation. It requires an exact domain, canonical ordering, distinct commitments, checked key lengths, and binding of threshold, suite and version. Signers must authenticate the full policy and their position in it. Recovery must retain the complete commitment list, including absent cosigners. Unknown or substituted policy data cannot be repaired by having two surviving private keys.

The full-key format remains a useful audit baseline. SHA-512 commitments avoid introducing a short collision-binding layer here; they do not resolve the separate limitations of the candidate's 32-byte output commitment.

## Signing interface, entropy and restoration

The reference interface is **pure ML-DSA with the specified context and transaction message**. Consensus implementations must reject incorrect lengths and preserve the standard's encodings. Its internal 64-byte representative is public-key-dependent: `tr = SHAKE256(pk, 64)` and `mu = SHAKE256(tr || M_prime, 64)`. Computing it in another module is permitted; substituting an arbitrary transaction digest is not equivalent. A signer must validate transaction intent rather than blindly trust a host-provided representative. Application prehashes also need adequate collision resistance. These constraints follow [FIPS 204, Sections 3.6 and 5.4, Algorithms 7-8](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.204.pdf).

The wallet profile should require 256-bit seed entropy for the intended security target, use hedged signing, and handle randomness failures explicitly. Expanding a weaker seed does not increase its entropy. Restored copies must reproduce the same keys and policy without a consumed-leaf history. Conflicting transactions remain possible; cryptographic statelessness does not synchronize balances or user intent.

Physical testing remains essential. Fault injection, power leakage, compiler behavior, memory handling, and a compromised display can defeat a mathematically sound algorithm. Hardware suitability requires measured implementations, not estimates from signature lengths. The [FIPS 204 landing page](https://csrc.nist.gov/pubs/fips/204/final) also lists a July 31, 2026 potential-updates spreadsheet. Its contents were not retrieved for this record; reconciliation with current errata is an implementation gate.

## Why the alternatives are not the default

**Hash-based signatures.** Full SLH-256s offers a valuable assumption-diversity alternative with a large cost. Its standard supports a finite lifetime signing budget, rather than unlimited mathematical use. Physical protection still matters: [RFC 9814, Section 5](https://www.rfc-editor.org/rfc/rfc9814.html#section-5) warns that checking an SLH signature before release is insufficient against the cited fault attacks. A hash-based choice is not a hardware-security guarantee.

**Limited-use stateless schemes.** [SP 800-230, Section 3](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-230.ipd.pdf) requires the `2^24` bound to hold across every device sharing a key throughout its lifetime. Unbroadcast signatures count. Its status is draft, and its operational conditions must be established. This is different from one-time-leaf reuse, but unsuitable assumptions about cloned devices or signing requests could reintroduce state-management requirements.

**SHRINCS.** Its stateless component uses a `2^40` budget. Its [rationale](https://raw.githubusercontent.com/SHRINCS/shrincs-bip/main/SHRINCS.md) explicitly considers off-chain use and adversarial requests. The general verifier accepts either component; a stateless-only authorization would need an enforced restriction. The revised candidate instead selects a standardized Category 5 suite. That is a different objective, not evidence that SHRINCS is cryptographically broken.

**Falcon/FN-DSA.** NIST still describes [FIPS 206 as in development](https://csrc.nist.gov/projects/post-quantum-cryptography/post-quantum-cryptography-standardization). Numerical sampling and key generation require care. [NIST's May 2026 validation research](https://csrc.nist.gov/pubs/other/2026/05/16/black-box-validation-of-falcon-key-generation-unde/final) discusses multiple valid keys arising from a seed through numerical variation. A wallet must demonstrate reproducible recovery or back up sufficient key material; compact reference signatures do not establish that property.

**Lattice-plus-hash AND composition.** Requiring ML-DSA-87 and SLH-256s would use **37,075 bytes** of keys and signatures per participant before framing. It could hedge an algorithm-specific failure, conditional on proper binding and composition. It would not protect against every common implementation failure. NIST's [dual-signature guidance](https://csrc.nist.gov/Projects/post-quantum-cryptography/faqs) requires all components to verify and leaves engineering costs and independent review to the application. This proposal does not claim a standardized Bitcoin composite construction.

## What remains unresolved

Compact threshold signing is active research, not an assumed saving. NIST's [TALUS presentation](https://csrc.nist.gov/presentations/2026/tcpt2-2a1) records a revision addressing an earlier key-recovery attack. The baseline consequently uses independent signatures; threshold protocols would require their own evidence.

The 32-byte policy root, existing Bitcoin transaction identifiers, migration from vulnerable outputs, verification limits, hardware recovery, and deployment rules remain separate constraints. Stronger signatures do not make every surrounding component Category 5. The decision must be revisited if cryptanalysis, reproducibility tests, implementation measurements, or economic analysis reject its assumptions. It is a candidate for serious review, not a claim of permanent quantum immunity or a completed upgrade.
