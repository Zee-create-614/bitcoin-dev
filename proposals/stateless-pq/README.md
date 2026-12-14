<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Stateless post-quantum Bitcoin authorization

**Research draft · version 0.2.0 · December 14, 2026**

This proposal studies a fixed Bitcoin authorization format that requires stateless post-quantum signatures, with no elliptic-curve spending alternative. It includes wallet recovery, legacy migration, transaction costs and explicit deployment gates. The current candidate uses **ML-DSA-87**, a standardized NIST Category 5 signature scheme. That category describes the primitive, not every security property of Bitcoin.

**Status:** unnumbered, AI-assisted discussion draft in the maintainer's fork. No network upgrade, allocated witness version, working signature/consensus implementation, independent human security audit or activation recommendation is claimed. Do not create or fund experimental addresses from this text.

## Start here

| Document | What it establishes |
| --- | --- |
| [Design rationale](docs/proposal.md) | Requirements, alternatives, decisions, tradeoffs and reasons to reject the design |
| [BIP-style candidate specification](bip-stateless-pq-authorization.md) | Exact policy/witness encodings, domains, signing message and proposed authorization rules |
| [Signature choice](docs/signature-choice.md) | ML-DSA, SLH-DSA, SHRINCS, Falcon/FN-DSA and hybrid comparison |
| [Migration](docs/migration.md) | Exposure of existing outputs, timing constraints and limits of rescue after a break |
| [Recovery](docs/recovery.md) | Entropy, static policy metadata, multisig restoration and device requirements |
| [Threat model](docs/threat-model.md) | Protected operations, assumptions, residual hash limits and common failure modes |
| [Costs and reproducible calculation](docs/costs.md) | Full witness accounting, fees, the executable model and its limits |
| [Related work](docs/related-work.md) | Current proposals, version differences and the case for reusing existing work |
| [Review and acceptance gates](docs/review.md) | Required implementation evidence, external review and stop conditions |
| [Evidence record](docs/evidence.md) | What was actually checked and what remains untested |

## What changed from the first draft?

- **Signature selection now has an explicit decision record.** ML-DSA-87 replaces the earlier SLH-DSA-128s baseline as the candidate. This introduces lattice assumptions and raises the signature security target; it is not a claim that one family is universally superior.
- **Unused multisig public keys need not be transmitted.** A complete policy contains 64-byte identifiers; a spend reveals only the selected full keys and signatures. The simpler full-key approach is measured separately.
- **New transaction commitments use SHA-512 throughout.** Wider final and component hashes avoid retaining the old application's short collision-binding layer. The 32-byte output root and existing transaction IDs remain explicit limitations.
- **Migration and recovery are part of the analysis.** Existing ECC outputs must move while their authorization is still secure. A firmware update does not retroactively protect them.
- **Costs are executable arithmetic.** The repository includes a Python serialization model and a checked CSV, with no claims of cryptographic or runtime testing.

The [v0.1 snapshot](https://github.com/Zee-create-614/bitcoin-dev/tree/43a130dcd481449b134f4cc35e97e03aaa3ac1ab/proposals/stateless-pq) is preserved in Git history. The branch retains its original name; the document version above identifies the current revision.

## The proposed authorization contract

For outputs of this format, every valid spend must contain the required stateless ML-DSA-87 authorizations. The format contains no ECC-only path, signing-counter-dependent alternative, hidden recovery branch or unknown-version success rule. Restoring a wallet must not require consumed signing-slot history; authentic static policy metadata and sufficient signing secrets are still necessary.

A new fixed format has costs: it consumes consensus complexity, exposes the full participant policy when spent, and excludes arbitrary script contracts. A strictly registered P2MR profile might meet the practical requirements more simply. That comparison is a central review question.

## Calculated transaction sizes

One input, two 34-byte output scripts, ordinary witness weighting, no additional discount:

| Authorization | Single-key example | 2-of-3 example |
| --- | ---: | ---: |
| Current Taproot comparison | 154 vB | 206 vB |
| Original SLH-DSA-128s draft | 2,112 vB | 4,094 vB |
| ML-DSA-87 with full public-key policy | 1,946 vB | 4,400 vB |
| **Revised ML-DSA-87 candidate** | **1,962 vB** | **3,801 vB** |
| SLH-DSA-256s full-key comparison | 7,604 vB | 15,086 vB |

These examples are different security constructions. The revised candidate remains about **12.7 times** and **18.5 times** the respective Taproot comparison sizes. It removes the stateful-path fee choice inside this format; it does not solve Bitcoin-wide fee incentives or make additional network data free. [Assumptions and commands](docs/costs.md).

## What is still required?

The next evidence must include independent signature and consensus implementations, exact valid/invalid integration vectors, adversarial resource measurements, compatible wallet transport/derivation, recovery on real signing hardware, and external cryptographic and Bitcoin consensus review. A calibrated work budget and activation plan do not exist yet.

The credible claim is a specified candidate with a reproducible price and explicit assumptions. "Quantum-proof forever" is not an established property. Rejecting or folding this work into an existing proposal would be a valid review outcome.

Maintainer: [Zee-create-614](https://github.com/Zee-create-614). Prepared with AI assistance; no endorsement by Mike Belshe, Bitcoin maintainers, standards bodies or wallet vendors is implied. Formal numbering and upstream submission follow [BIP 3](https://github.com/bitcoin/bips/blob/master/bip-0003.md). [BSD-2-Clause license](LICENSE).
