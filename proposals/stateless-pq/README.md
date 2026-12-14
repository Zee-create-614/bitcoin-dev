<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Stateless post-quantum Bitcoin spending

**Unnumbered discussion draft · version 0.1.0 · 2026-12-13**

This draft proposes a narrowly scoped Bitcoin output design for stateless post-quantum authorization and predictable wallet recovery. It is intended for public technical review and is published in the `proposals/stateless-pq/` directory on a dedicated branch of the maintainer's Bitcoin fork.

The candidate uses **SLH-DSA-SHA2-128s exactly as specified by NIST FIPS 205** and a fixed single-key or threshold policy. It accepts neither stateful signatures nor an alternative elliptic-curve spending path. Its purpose is to examine whether removing persistent signing-slot state is worth the substantial transaction cost and reduced script flexibility.

**This is a proposal, not an assigned BIP, Bitcoin upgrade, wallet, reference implementation, security proof, or recommendation to move funds.** No witness version has been assigned. Do not generate or fund real addresses from this document.

## Read the proposal

| Document | Purpose |
| --- | --- |
| [BIP-style draft](bip-stateless-hash-signature-outputs.md) | Candidate serialization, authorization, transaction commitment, and consensus boundaries |
| [Proposal and rationale](docs/proposal.md) | The problem, design choices, alternatives, and reasons to reject the candidate |
| [Recovery and multisig requirements](docs/recovery.md) | Static backup information, signer behavior, and interoperability work |
| [Threat model](docs/threat-model.md) | Security claims, assumptions, failure cases, and exclusions |
| [Transaction cost analysis](docs/costs.md) | Reproducible byte accounting; calculations, not execution benchmarks |
| [Related work and references](docs/related-work.md) | Existing proposals and standards this work builds on |
| [Review questions and test plan](docs/review.md) | Unresolved decisions and tests that have not yet been implemented |

## What is concrete, and what is unfinished?

The draft defines a candidate fixed-policy encoding, exact witness layout, a transaction digest, and verification conditions. The proposed witness version remains symbolic. A deployment specification would still need an allocated witness version, a calibrated verification-work budget, activation rules, a reference implementation, interoperable wallet transport and derivation rules, test vectors, and independent review.

No code implementing signing, verification, or consensus is included. No cryptographic test vectors or performance results are claimed. The CSV in [data/transaction-costs.csv](data/transaction-costs.csv) contains calculated serialization sizes under the assumptions in the cost document.

## The central trade-off

For one input and two outputs with 34-byte scriptPubKeys, using current witness weighting:

| Authorization | Calculated transaction size |
| --- | ---: |
| Current Taproot single-key, 64-byte signature | 154 vB |
| Candidate stateless 1-of-1 | 2,112 vB |
| Current Taproot script-path 2-of-3, specified example | 206 vB |
| Candidate stateless 2-of-3 | 4,094 vB |

These are different security constructions, not interchangeable products. At an equal fee rate, the candidate examples cost approximately 13.7 times and 19.9 times their respective current examples. The draft does **not** claim cheaper transactions or stronger security in every dimension.

## Scope and contribution

Stateless signatures, SLH-DSA, SHRINCS's stateless component, and post-quantum wallet descriptors are existing work. This draft claims no invention of those primitives. Its candidate contribution is the combination of an explicitly restricted spending format, recovery requirements, and transparent cost accounting. Whether that merits a separate BIP or belongs in another proposal is a review question.

The fixed format deliberately excludes arbitrary scripts, hidden recovery branches, ECC-only alternatives, and stateful signature modes. It does not change legacy coins or propose freezing them. It does not provide Lightning, script-enforced timelocks, signature aggregation, or a compact threshold-signature protocol.

## Publication and authorship

Maintainer: [Zee-create-614](https://github.com/Zee-create-614). The [review questions](docs/review.md) identify the most useful areas for feedback. Reviews should cite the document, section and version, and give a specific correction or counterexample where possible.

Prepared with AI assistance at the repository owner's request. Publication is not evidence of independent cryptographic review. Reviewers should verify the cited standards, encodings, threat assumptions, and arithmetic. No endorsement by Mike Belshe, the SHRINCS authors, Bitcoin developers, hardware-wallet vendors, or any standards body is implied.

This own-fork draft has not been submitted to `bitcoin/bips` or the Bitcoin Development Mailing List. BIP numbers are assigned by BIP editors under [BIP 3](https://github.com/bitcoin/bips/blob/master/bip-0003.md). A public GitHub draft is an early discussion artifact, not network acceptance.

Licensed under [BSD-2-Clause](LICENSE).
