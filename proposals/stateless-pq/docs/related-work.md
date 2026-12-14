<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Related work and references

Source review date: 2026-12-13. Draft proposals may change. A GitHub pull-request number is not a BIP number or evidence of adoption.

| Work | Relationship to this proposal |
| --- | --- |
| [FIPS 205: SLH-DSA](https://csrc.nist.gov/pubs/fips/205/final) | Supplies the existing stateless signature baseline. This repository claims no new cryptographic primitive. |
| [SHRINCS, PR 2407](https://github.com/bitcoin/bips/pull/2407) | Already combines stateful and stateless signing. Its stateless component must be included in comparisons; statelessness alone is not a novel contribution. |
| [SHRINCS state-management guide](https://github.com/SHRINCS/shrincs-bip/blob/main/docs/state.md) | Documents the operational burden motivating this discussion. |
| [BIP 360: P2MR](https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki) | Proposes an output container without Taproot's key path. It does not by itself supply this candidate's fixed stateless authorization rule. |
| [December 7 cryptography-upgrade design](https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338) | Discusses SHRINCS, P-521, hybrids and ECC disabling. The present draft studies a much narrower fixed-format alternative. |
| [PQDESC, PR 2409](https://github.com/bitcoin/bips/pull/2409) | Relevant existing work on PQ derivation, descriptors and PSBT fields. This repository deliberately allocates none of those encodings. |
| [P2MR ML-DSA-65, PR 2398](https://github.com/bitcoin/bips/pull/2398) | Existing PQ transaction-authorization design using a different primitive and container. |
| [Hybrid ML-DSA-44, PR 2410](https://github.com/bitcoin/bips/pull/2410) | Existing work on combining conventional and PQ authorization. |
| [Stateless SHRINCS size research](https://delvingbitcoin.org/t/reducing-the-stateless-shrincs-signature-size-constructions-trade-offs-and-open-research/3454) | Active work on the size problem. Research estimates must not be mistaken for proven, deployed replacements. |
| [RFC 10033](https://www.rfc-editor.org/rfc/rfc10033.html) | Operational guidance on state, backups and duplicate signing instances. |
| [NIST SP 800-208](https://csrc.nist.gov/News/2020/stateful-hash-based-signature-schemes-sp-800-208) | Guidance for carefully controlled deployment of stateful hash signatures. It is not an assessment rejecting SHRINCS as a whole. |

## Bitcoin serialization and process references

- [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki): witness structure, versioning, and weight.
- [BIP 340](https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki): tagged hashing and the conventional Schnorr baseline.
- [BIP 341](https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki): Taproot and motivations for transaction commitments.
- [BIP 342](https://github.com/bitcoin/bips/blob/master/bip-0342.mediawiki): Tapscript behavior and resource constraints that should not silently be inherited by a new interpreter.
- [BIP 3](https://github.com/bitcoin/bips/blob/master/bip-0003.md): current BIP process, formatting and number assignment.
- [Bitcoin Development Mailing List](https://groups.google.com/g/bitcoindev): public technical discussion in the formal BIP process.
- [Delving Bitcoin](https://delvingbitcoin.org/): technical research and proposal discussion.

## Attribution and independence

Discussion of operational signing risk motivated the question explored here. No claim is made that a particular commentator proposed, endorsed, reviewed, or coauthored this candidate.

This repository is independent of the projects listed above. Its value must be assessed against their current work; neither a different title nor an independently written document establishes novelty. If an existing proposal can meet the requirements with fewer consensus changes, that is a reason to revise or retire this candidate.
