<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Design rationale and decision record

Version 0.2.0 · 2026-12-14 · Research and design draft

## Problem and intended users

The intended user is a Bitcoin holder who wants long-lived self-custody with safe backup restoration and ordinary independent-key multisig. The holder may lose a device, restore an old seed, operate multiple restored copies, replace an unconfirmed transaction or lose one cosigner. None of those events should require reconstruction of consumed one-time signing slots to avoid key compromise.

The threat model also allows an attacker to recover elliptic-curve private keys from known public keys using a cryptanalytically relevant quantum computer. Changing to a larger elliptic curve does not remove that class of attack. The proposal consequently requires post-quantum authorization on every accepted path inside its candidate output type. [NIST's transition guidance](https://nvlpubs.nist.gov/nistpubs/ir/2026/NIST.IR.8547.pdf) distinguishes quantum-vulnerable ECC signatures from the standardized post-quantum alternatives.

These requirements do not establish permanent security. The proposal must identify the assumed signature and hash problems, the allowed attacker interactions and the limits of each claim. A hardware bug, stolen seed, compromised quorum or future break of the selected PQ algorithm can still defeat a wallet.

## Requirements and the candidate response

| Requirement | Candidate response | Remaining question |
| --- | --- | --- |
| No authorization based solely on ECC | Fixed native output with no ECC key path or script branch | Does a separate output type justify its consensus cost? |
| No consumed-leaf state needed after restore | Unchanged stateless ML-DSA-87 | Can actual devices preserve implementation security and reproducible recovery? |
| High standardized signature target | Category 5 primitive, 256-bit entropy requirement | Are lattice assumptions and implementation maturity acceptable for Bitcoin? |
| Bind what the user approves | 64-byte transaction subhashes and final message, fixed context, complete policy binding | Independent transcript and adversarial review |
| Practical multisig | Commit all participants; reveal only the selected full keys and signatures | Does the added binding layer justify its byte savings? |
| Recover with the intended quorum | Static full policy metadata plus surviving secrets | Exact derivation, discovery and wallet transport interoperability |
| Honest resource accounting | Ordinary weight, full public-key costs, executable model | Worst-case CPU/memory and migration capacity measurements |
| Long-term operation | Explicit legacy migration and future authorized suite rotation | Activation, migration timing, economic feasibility and review |

## Why the original choice was insufficient

The first draft selected SLH-DSA-SHA2-128s as a small standardized hash-based baseline. It specified a fixed authorization rule but did not adequately compare stronger stateless schemes, examine the full migration problem or demonstrate hardware suitability. Simply replacing "128" with "256" would leave those omissions and increase costs sharply.

The current revision instead makes the algorithm decision explicit, considers public-key costs in multisig, widens newly introduced transaction-binding hashes and documents residual constraints. It does not claim that a more detailed document is a completed security evaluation.

## Why ML-DSA-87 is the primary candidate

[ML-DSA-87](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.204.pdf) is standardized and stateless, with a Category 5 target. Its public key plus signature occupies 7,219 bytes, compared with 7,888 bytes for the original SLH-DSA-128s suite and 29,856 bytes for full SLH-DSA-256s. Those are primitive-level totals, not transaction measurements.

This makes it a credible candidate for the high-security, stateless requirement without the size of the full hash-based Category 5 alternative. It introduces lattice assumptions and implementation demands that the hash-based option does not share. Those tradeoffs are material; the proposal does not label ML-DSA universally stronger or hash-based signatures obsolete. [The signature decision record](signature-choice.md) compares both families, SHRINCS, limited-use variants, Falcon/FN-DSA and AND hybrids.

The default profile has one suite. An implementation cannot silently choose a smaller parameter set or classical fallback to reduce fees. Optional comparisons in this repository are research alternatives, not additional accepted witness modes.

## Why commit to participant keys?

An ML-DSA-87 public key is 2,592 bytes. Revealing all three in a 2-of-3 spend would materially increase costs. The candidate policy instead contains a sorted list of 64-byte public-key identifiers and the threshold. A spend reveals the full policy and the public keys of the actual signers.

The identifiers use domain-separated SHA-512, with exact canonical public-key bytes. This avoids introducing a short collision-binding hash at the key-identifier layer. It adds a parser and a binding obligation that the simpler full-key policy lacks. The size model includes both alternatives: the commitment format adds 16 vB to the 1-of-1 example and saves 599 vB in the 2-of-3 example. It is a multisig optimization, not an across-the-board improvement.

The format still reveals the participant count, threshold and all identifiers when spent. It provides no compact threshold signature or participant anonymity claim. Policy backups must retain the entire list so loss of one participant does not make a 2-of-3 wallet impossible to reconstruct.

## Fixed output versus restricted P2MR

[BIP 360](https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki) removes the Taproot key path and offers a useful container for future PQ authorization. A correctly constructed and registered P2MR policy can exclude unsafe branches. It also supports scripts and future contracts that this fixed format excludes.

The fixed output's proposed benefit is a simple rule enforced for the whole output type: no valid path can use a different signature suite or a hidden branch. With a general tree, verifying one revealed safe leaf does not establish the contents of every other leaf; wallet registration must validate the whole intended construction. Neither distinction implies that all P2MR policies are unsafe.

| Choice | Benefit | Cost |
| --- | --- | --- |
| Fixed native policy | Narrow consensus parser and enforced absence of alternate authorization modes | New witness allocation, reduced script flexibility, new integration review |
| Restricted P2MR wallet profile | Reuses a general container and preserves broader script options | Complete policy construction/registration must establish the same no-bypass property |
| General P2MR with a classical alternative | Smaller familiar spending path while its assumptions hold | Protection depends on disabling or migrating away from that path before exploitation |

A new output type has not yet earned adoption. A demonstrated restricted P2MR solution with adequate recovery and lower integration cost would be a reason to fold this work into that proposal.

## Addressing the operational and fee objections

The screenshots motivating this work raise a practical concern: a cheaper stateful signature can encourage wallets to accept an additional operational failure mode. This proposal removes that particular choice within its output type. Correct restoration, concurrent copies and unbroadcast transactions do not require consumed-leaf records.

SHRINCS already addresses static backups through a stateless fallback. Its stateful route is not inherently broken; it requires reliable operational controls. The comparison must consider those controls fairly. See the [SHRINCS specification and state guide](https://github.com/SHRINCS/shrincs-bip).

The candidate does not remove every cost/security tradeoff. Its example spends are still 12.7 times and 18.5 times the respective current Taproot comparison sizes. A new discount would change how users pay for data, not remove that data from bandwidth, propagation or storage. No additional discount is included.

Wallet requirements therefore include safe change, fee-aware output sizing, batching where authorization permits it, and avoiding outputs whose expected spending cost would overwhelm their value. Consolidation can reduce later input counts but consumes space itself and can reduce privacy. Compact threshold protocols, aggregation and compressed experimental schemes are separate research, not assumed savings.

## Long-term solution means recovery and a migration path

An existing output remains governed by its existing spending condition. Public keys exposed on-chain, through a reused address, xpub or another chain can face long-exposure risk. Previously hidden ECC keys can become exposed when signing and broadcasting. Migration needs to finish while the old authorization remains secure; it is not guaranteed after a sudden break.

The candidate contains no rescue promise based solely on a legacy key an attacker can also recover. It proposes neither a legacy-coin freeze nor a rule deciding the rightful owner of compromised coins. [Migration analysis](migration.md) and [recovery requirements](recovery.md) make these boundaries concrete.

Long-term cryptographic agility also has a cost. Fail-closed versions cannot simply start accepting a new suite without consensus analysis. The proposed route is a separately activated format and an authorized transfer before the old assumptions fail, not an indefinitely upgradeable address or a hidden ECC escape.

## What would justify proceeding?

The work should proceed only if the proposed guarantees survive external review and their measured cost is acceptable. The next evidence is exact interoperation, adverse-case verification limits, tested hardware restoration, a complete wallet transport/derivation specification and an economic assessment. [Review gates](review.md) contain explicit acceptance and stop conditions.

The current reproducible result is byte accounting. No signature implementation, independent human audit or activation readiness is claimed. Replacing this candidate with a better existing proposal is a successful engineering outcome if it meets the stated requirements more reliably.
