<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Recovery and wallet interoperability

Research revision 0.2.0 — 2026-12-14.

These are requirements for future wallet integration with the [candidate specification](../bip-stateless-pq-authorization.md), not a claim that an existing wallet implements it. No descriptor spelling, derivation path, PSBT field number, hardware support, or complete interoperable recovery format is allocated here. Those remain deployment blockers.

## 1. The recovery contract

The fixed m-of-n policy commits to all n sorted 64-byte identifiers of canonical ML-DSA-87 public keys. Spending reveals that complete commitment list, but only the m selected public keys and m signatures. Recovery therefore requires:

- At least m surviving participant signing secrets, or seeds plus a fully specified derivation that reproduces those secrets.
- The exact complete policy: its version, threshold and all n public-key commitments in canonical order.
- Authentic metadata sufficient to reproduce and recognize the output, including network, activated witness version and the applicable derivation and discovery conventions.

The n-m absent participants' secret seeds and full public keys are not required by this witness format if their commitments are available. The policy cannot be reconstructed from m seeds alone when the remaining commitments are missing. This distinction is a deliberate reason to use a committed-key-list policy and must be tested against the simpler full-key-list alternative.

The benefit is restoration without a history of consumed one-time signing slots. It is not seed-only recovery of arbitrary multisig policies, perfect discovery from incomplete backups, or immunity from losing too many secrets.

| Example: 2-of-3 recovery | Result required by this design |
| --- | --- |
| Two correct participant secrets, their derivation metadata, and all three authentic commitments | Reconstruct the original policy and sign with the two surviving keys. |
| Two correct participant secrets but the third commitment is lost | Incomplete recovery unless an authenticated source supplies that commitment. Do not replace it with a new key. |
| One surviving participant secret and all commitments | Cannot spend; public records do not reduce the threshold. |
| Two restored devices containing the same participant secret | One participant, not a two-signature quorum. |

## 2. What must be backed up

An eventual portable format must unambiguously identify the network, assigned witness version, cryptographic suite, policy version, m, n and every sorted commitment. It must associate commitments with recognizable participant identities without making that display mapping consensus data. It must also record exact private-key derivation rules and their version, key-generation inputs, domain separation, and account/branch/index information where those concepts are supported.

For each funded or potentially funded receiving policy, recovery must have the public commitment list or a specified mechanism that reliably reconstructs it without requiring unavailable participants. Metadata must permit a signer to authenticate the intended policy and detect substitution. A checksum detects accidental corruption; by itself it does not authenticate an adversarial coordinator's policy.

Public policy records are not spending secrets, but exposing them can reveal ownership relationships and participant structure. Their integrity, availability and privacy matter. Protect them in backups separately from the secrecy requirements for signing material, with enough redundancy that loss of one participant does not also destroy the only complete policy record.

This is a semantic backup contract, not a wire format. Defining its canonical encoding, integrity mechanism and cross-vendor behavior is required before a wallet can claim conforming recovery.

## 3. Entropy and derivation

The candidate wallet profile requires signing material generated with at least 256 bits of entropy for its intended primitive target. Fresh, independent 256-bit participant roots are recommended. A 128-bit seed expanded into a longer byte string still provides at most its original entropy. Distinct derived keys from a single root are not independent against compromise of that root.

[FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) specifies the ML-DSA algorithm, but it does not supply this proposal's complete wallet derivation, account, discovery and backup standard. A reviewed mapping from participant root and derivation metadata to exact FIPS key-generation inputs remains necessary. This document intentionally does not invent an interoperable KDF by implication or reuse an unallocated descriptor field.

An old elliptic-curve private key must not be the sole new PQ secret when the migration threat includes recovery of that ECC key. [BIP 32](https://github.com/bitcoin/bips/blob/master/bip-0032.mediawiki) makes the chain code public in an xpub. If the corresponding point's private scalar is recovered, the attacker has the extended private key at that node and can derive both normal and hardened descendants below it. That is an inference from BIP 32's derivation rules; it does not prove that the original seed or a hardened ancestor has been recovered. Reusing a seed needs a separate assessment of its entropy and exposure.

## 4. Receiving policies and discovery

ML-DSA does not automatically inherit BIP 32's public child-derivation arithmetic. A watch-only coordinator may need public keys or commitments precomputed by each participant, interaction with signers, or another separately reviewed derivation construction. A range of future receiving addresses cannot be assumed derivable from an ECC-style xpub.

For a precomputed pool, the wallet must preserve the complete policy record before accepting funds to that policy, maintain a documented allocation/discovery convention, and make the necessary records recoverable without all n signers. A restored cursor may repeat a receiving address or complicate discovery; it must not cause reuse of a one-time cryptographic signing slot because this suite has no such allocation requirement.

“Static metadata” means policy information independent of each signing event. It does not mean one universal backup remains sufficient after creating unlimited new accounts, adding participants or extending receiving pools. The exact update, authentication and recovery behavior of those records remains part of the wallet specification to be completed.

## 5. Policy registration and transaction review

Each signer must establish the intended policy, verify its full commitment list and threshold, and recompute the output commitment. It must reject substituted keys, a reduced threshold, an unintended suite or output format, or a host's claim that an unfamiliar policy is safe. Distinct identifiers do not prove that different humans independently control the corresponding secrets.

Signers must review transaction recipients, amounts, total fee and change and authenticate the spent-output data required by the new message. The candidate commits to every input's amount and script and every output; therefore a coordinator must provide those data. It must not replace transaction review with an unauthenticated host-provided message digest or internal ML-DSA message representative.

Change must match an authenticated intended policy. Rekeying or changing the threshold requires a valid spend into a new output and explicit registration of the replacement policy. A missing participant cannot be silently replaced inside an existing commitment.

The format uses m independent full signatures, not a compact threshold-signature or aggregation protocol. A common break of ML-DSA remains a common failure across those signatures. Multisig addresses individual key compromise and operational control; it does not create primitive diversity.

## 6. Restore without signing history

A future interoperable procedure must restore each available participant's signing material, import authentic public policy and derivation records, regenerate the selected keys, recompute canonical policy bytes and output commitments, discover relevant UTXOs, review the replacement transaction and produce new signatures.

This procedure must remain cryptographically safe after an unbroadcast signature, an aborted signing session, replacement-by-fee, or restoration on another device. Different transactions still require different signatures under the candidate's all-inputs/all-outputs message. Two restored copies may sign conflicting transactions; the absence of a one-time-slot hazard does not remove Bitcoin's double-spend rules or coordination requirements.

Statelessness also does not prevent poor randomness, side-channel leakage, fault attacks, malicious firmware or signing an attacker's destination. The FIPS hedged signing mode and any deterministic mode need explicit implementation and hardware-security treatment. A restored device's safety cannot be inferred solely from the absence of a counter.

## 7. Existing interoperability work is a starting point

[PQDESC PR 2409 at commit 77f6856](https://github.com/quantova-inc/bips/blob/77f685607b256fc78f72171b8c6b4782374deeed/bip-pqdesc.mediawiki) proposes PQ derivation, descriptors and PSBT fields. The reviewed draft specifies ML-DSA-44 and SLH-DSA-SHA2-128s and models one public key and signature per algorithm per input. It does not already define this candidate's ML-DSA-87 m-of-n policy, selected-key indices, 64-byte commitment lists or recovery contract.

The proposal should coordinate with that work, identify the additional semantics and obtain interoperable encodings through the relevant process. It must not relabel a current algorithm identifier, infer support from a general PSBT parser, or claim automatic hardware-wallet compatibility. The differences are deployment work, not minor spelling choices.

## 8. Required future interoperability tests

| Scenario | Required outcome |
| --- | --- |
| Original device destroyed; m correct secrets and complete policy available | Reconstruct the same output and spend with the surviving quorum. |
| One participant permanently absent in 2-of-3 | Two remaining participants recover without the absent secret or full public key, using its authentic commitment. |
| Required commitment or derivation record missing | Explicit incomplete recovery; no guessed policy or false success. |
| Old backup restored after an unbroadcast signature | Sign without a consumed-slot history. |
| Two copies of one participant sign conflicting transactions | Each signature verifies individually; normal double-spend rules apply. |
| Coordinator supplies different threshold, key order or commitments | Reject substitution rather than sign a familiar-looking weaker policy. |
| Replacement transaction changes fee, destination or another committed field | Existing signatures do not authorize the changed message; obtain new signatures. |
| Receiving pool extends beyond the backed-up records | Documented discovery/recovery behavior; no silent claim that a seed restores missing cosigner metadata. |
| Device cannot safely support the suite's resources | Explicit lack of support; no downgrade to ECC, a smaller suite or stateful signing. |
| Two independent wallet implementations exchange a recovery package and signing request | Reconstruct identical policy/output bytes and verify identical authorization semantics. |

These are planned tests, not executed results. No present hardware-wallet or custody-system support is established by this document.

## 9. Inheritance and continued access

Heirs and replacement operators need access arrangements for the required quorum and authentic policy/derivation records. The fixed policy has no alternate inheritance or time-delayed recovery branch. Backups must be tested before funding, reviewed when participants or receiving records change, and transferred securely as operational custody changes. If too many secrets or necessary policy records are lost, the absence of a signing counter does not make recovery possible.
