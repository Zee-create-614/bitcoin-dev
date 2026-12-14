<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Related work and architectural alternatives

Research revision 0.2.0 — source review date 2026-12-14.

This proposal uses existing primitives and builds on existing Bitcoin research. It does not claim that stateless signatures, public-key commitments, multisig, or ML-DSA-87 are new. Draft proposals can change; the snapshots below identify the versions compared. A pull-request number is not a BIP number, and either a number or a published draft is not evidence of Bitcoin activation.

## 1. Standards and established Bitcoin interfaces

| Primary source | Relevance and limit |
| --- | --- |
| [FIPS 204: ML-DSA](https://csrc.nist.gov/pubs/fips/204/final) | Supplies the unchanged ML-DSA-87 primitive selected for review. The standard does not certify this candidate's Bitcoin integration, hardware implementation or wallet format. |
| [FIPS 205: SLH-DSA](https://csrc.nist.gov/pubs/fips/205/final) | Stateless hash-based alternative with a different assumption set. It remains a required comparison rather than being dismissed because its signatures are larger. |
| [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki) | Existing witness serialization, version recognition and weight rules. The 2–40-byte witness-program envelope matters: a 64-byte root cannot simply replace a 32-byte program within it. |
| [BIP 340](https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki) and [BIP 341](https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki) | Current Schnorr/Taproot baseline and transaction-commitment design. This candidate's SHA-512 transcript is a separate construction, not an unchanged TapSighash. |
| [BIP 32](https://github.com/bitcoin/bips/blob/master/bip-0032.mediawiki) | Current private/public child derivation and xpub structure. It supplies neither automatic ML-DSA public derivation nor protection after the extended key's ECC scalar is recovered. |
| [BIP 174](https://github.com/bitcoin/bips/blob/master/bip-0174.mediawiki), [BIP 370](https://github.com/bitcoin/bips/blob/master/bip-0370.mediawiki) and [BIP 380](https://github.com/bitcoin/bips/blob/master/bip-0380.mediawiki) | PSBT and descriptor foundations. General extensibility is not an allocation or interoperable implementation of this candidate's fields. |
| [NIST SP 800-208](https://csrc.nist.gov/pubs/sp/800/208/final) | Requirements for the approved stateful hash-based schemes covered by that publication. It informs operational analysis; it is not an assessment of every SHRINCS mode. |

The [signature decision record](signature-choice.md), [recovery requirements](recovery.md), and [migration analysis](migration.md) discuss the actual consequences. Algorithm labels and signature-byte counts alone are not a complete comparison.

## 2. Bitcoin proposals: reviewed snapshots

| Work and pinned snapshot | What it contributes | Implication for this candidate |
| --- | --- | --- |
| [BIP 360, P2MR v0.13.0; commit 5952047](https://github.com/bitcoin/bips/blob/59520473c15be207f36155a0c83f0351de260436/bip-0360.mediawiki) | A proposed script-tree output without Taproot's ECC key path. It distinguishes long-exposure protection from PQ signing against short exposure. | Direct alternative container. A restricted, fully registered PQ-only policy may meet much of the intended authorization requirement; an independent output needs justification. |
| [SHRINCS, PR 2407; commit 7bfbd44](https://github.com/SHRINCS/bips/blob/7bfbd444c4dd8b3899413509b4c0fec5a5c3a1de/bip-XXXX.md) | Combines stateful and stateless signing paths and considers backup and recovery behavior. | It is inaccurate to describe SHRINCS as exclusively stateful or incapable of static-backup recovery. Compare its stateless mode as well as its stateful efficiency and operational rules. |
| [P2MR ML-DSA-65, PR 2398; commit 65722ea](https://github.com/zhiran233/bips/blob/65722eafdf7ca42a8461d1df0c7367169da86ff9/bip-p2mr-mldsa65.md) | Proposes native ML-DSA-65 leaf validation inside P2MR, including a transaction message, resource rules and links to experimental implementation. | Much of the transaction-authorization design space is already being explored. Its container, parameter choice and message rules need a direct comparison. Implementation claims were not reproduced here. |
| [PQDESC, PR 2409; commit 77f6856](https://github.com/quantova-inc/bips/blob/77f685607b256fc78f72171b8c6b4782374deeed/bip-pqdesc.mediawiki) | Proposed PQ derivation, descriptors and PSBT fields for ML-DSA-44 and SLH-DSA-SHA2-128s. The reviewed version supports one public key/signature per algorithm per input. | It does not already define ML-DSA-87 m-of-n, selected-key indices or this commitment-list recovery contract. Coordinate extensions rather than claim compatibility or reuse identifiers. |
| [Hybrid ML-DSA-44, PR 2410; commit fb5d723](https://github.com/SCDO-MEL/bips/blob/fb5d723726aa0aa30a1119d1d36617259c4126bc/bip-hybrid-mldsa44-bind.md) | Describes binding conventional authorization and ML-DSA-44 in the SCDO context. | Relevant hybrid discussion, but the reviewed text does not supply a Bitcoin output format, witness rules, transaction digest or activation mechanism. It is not a complete deployed Bitcoin comparator. |
| [BIP 361, migration and legacy-signature sunset; commit da7cc67](https://github.com/bitcoin/bips/blob/da7cc678d522c7ff09d3d4e3b5de1a1ccc1e90c9/bip-0361.mediawiki) | Separate draft informational work on migration and restrictions on legacy authorization. | The candidate does not inherit its timelines, freeze rules or recovery assumptions. A new output and a legacy sunset are different decisions. |
| [Quantum-vulnerability taxonomy, PR 2294; commit 89b9ef8](https://github.com/duncan0k/bips/blob/89b9ef8ea23564372654097ddc5e0618172a7a8d/bip-0362.md) | Proposed classification of output exposure, including information that blockchain scanning cannot observe. | Useful input to a migration inventory. A measured chain-only quantity must not be presented as a complete measurement of all exposed keys. |

These pins describe the review performed for this revision, not a commitment that the proposals will retain those interfaces. Before any interoperability or implementation work, reviewers must reconcile their current versions and dependencies.

### A material example of version drift

BIP 360 v0.13.0 restores script execution for a depth-zero Merkle tree. Its earlier v0.12.0 behavior had treated a depth-zero tree as anyone-can-spend. The reviewed ML-DSA-65 draft still describes depth zero as succeeding without leaf execution and requires a minimum nonzero Merkle depth.

The latter proposal can impose an additional restriction if intended, but its explanation is not the current P2MR rule. Copying that assumption would produce an incorrect comparison and could distort architecture choices. The review baseline here is the pinned v0.13.0 BIP 360 text. None of these proposed rules is represented as already activated on Bitcoin.

## 3. The broader cryptography-upgrade discussion

The [December 7 cryptography-upgrade design](https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338/1) considers SHRINCS, P-521, recovery approaches and management of an ECC transition. P-521 remains elliptic-curve cryptography; increasing its field size does not remove the discrete-logarithm problem attacked by Shor's algorithm. Its possible transition role is distinct from supplying a PQ authorization path.

This candidate makes a narrower choice: one stateless PQ suite and no independent ECC, stateful or script fallback inside its output. It should not present that restriction as proof that every alternative is weak. An AND composition requiring both an ECC signature and a PQ signature has different security properties from an OR policy allowing either; the complete spending rule determines whether ECC is a bypass. Operational risk, primitive diversity, costs and recovery still require comparison.

Removing the stateful option from one output format also does not prohibit cheaper legacy output types across Bitcoin. The fee concern motivating the proposal must be stated at that limited scope.

## 4. Does this need a separate native output?

That question remains open. The following alternatives must be assessed using the same complete transaction, recovery and adversarial-validation requirements.

| Architecture | Potential advantage | Cost or unresolved issue |
| --- | --- | --- |
| Candidate fixed native ML-DSA-87 m-of-n output | A recognized output has one consensus authorization parser; it cannot hide an ECC or stateful branch. It bounds n and exposes only selected full keys. | Needs its own witness-version allocation, parser, resource policy, message rules and wallet ecosystem. The key-commitment optimization adds binding assumptions. Restricted functionality is a deliberate limitation. |
| Fully registered PQ-only P2MR policy | Reuses a proposed script-tree container and can retain explicitly reviewed policy flexibility. A single known leaf with a completely verified tree can exclude hidden alternatives. | Needs the chosen PQ validation mechanism and rigorous whole-policy registration. Recognizing the container alone does not establish that every spend path is acceptable. |
| General PQ script operations or leaf interpreters | Supports more contracts, timing and recovery compositions. | Larger language, resource-accounting and wallet-review surface; selected branches alone cannot establish the security of hidden branches. |
| Simpler full-public-key fixed policy | Avoids the extra public-key commitment layer and simplifies what policy validation sees. | Reveals and pays for all n full keys, even when only m sign; static recovery records are larger. |

The table is architectural analysis, not measured proof that one option is superior. A fully specified, single-leaf P2MR construction can meet much of the same no-ECC-bypass objective when signers verify the complete committed policy. The candidate's extra property is the recognizable format's fixed consensus rule, not the invention of stateless PQ authorization.

No novelty claim is made for the exact combination without a broader literature and implementation review. If a modification to existing P2MR work meets the requirements with less consensus machinery, that is a reason to fold this proposal into that work or retire the separate format.

The experimental [Bitcoin2x repository](https://github.com/yoniassia/Bitcoin2x) also explores ML-DSA-87 and a P2MR-like design. It provides additional implementation context, not evidence of Bitcoin mainnet adoption or validation of this candidate. Its claims and performance were not independently reproduced in this review. Selecting ML-DSA-87 alone is therefore not a contribution sufficient to justify a new Bitcoin proposal.

## 5. Other research and its limits

- [Stateless SHRINCS size research](https://delvingbitcoin.org/t/reducing-the-stateless-shrincs-signature-size-constructions-trade-offs-and-open-research/3454) explores a relevant cost problem. Construction estimates need cryptographic review and concrete implementations before becoming replacement claims.
- [Commit-reveal for PQ migration](https://delvingbitcoin.org/t/commit-reveal-for-pq-migration/2419) and [ownership recovery after an ECC break](https://delvingbitcoin.org/t/what-survives-an-elliptic-curve-break-ownership-recovery-and-migration-of-existing-coins/3637) distinguish prior evidence and surviving secrets from a broken spending credential. They do not establish universal rescue of every old output.
- [RFC 9814, Section 4](https://www.rfc-editor.org/rfc/rfc9814.html#section-4) discusses external digest strength in a specific SLH-DSA/CMS integration. It illustrates why the full signed construction matters; it is not a normative Bitcoin or ML-DSA transaction rule.
- [BIP 3](https://github.com/bitcoin/bips/blob/master/bip-0003.md), the [Bitcoin Development Mailing List](https://groups.google.com/g/bitcoindev), and [Delving Bitcoin](https://delvingbitcoin.org/) describe or host the public proposal and review process. A document in an author's GitHub repository is not an assigned or accepted BIP.

No cited work establishes permanent quantum immunity, a reliable date for cryptographically relevant quantum computers, free signature aggregation, or automatic recovery after legacy key compromise. The [candidate specification](../bip-stateless-pq-authorization.md) and [review gates](review.md) retain those limits explicitly.

## Attribution

Discussion of operational signing risk motivated the question explored here. No commentator is represented as having proposed, endorsed, reviewed or coauthored this candidate. This repository is independent of the projects cited above. Prepared with AI assistance; no independent human cryptographic audit is implied.
