<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Threat model and security claims

Version 0.2.0 · 2026-12-14 · Research and design draft

## Protected operation and claim boundary

The candidate protects authorization of a spend from its proposed output type after a future activation. It is intended to remain secure when an attacker can recover elliptic-curve signing keys from their public keys, while the selected post-quantum signature and relevant hash assumptions still hold. This is a conditional security goal, not a claim of permanent quantum immunity or a security upgrade for every existing Bitcoin output.

The candidate uses ML-DSA-87 from FIPS 204. Its signature primitive has a NIST Category 5 target. That classification does **not** establish Category 5 security for the complete Bitcoin transaction, wallet, or blockchain. The retained 32-byte policy commitment and existing transaction identifiers are material boundaries described below.

This document describes expected properties of a design. It supplies neither a new cryptographic proof nor evidence that an implementation already has those properties.

## Candidate being assessed

The [main draft](../bip-stateless-pq-authorization.md) is authoritative for exact serialization and domains.

| Component | Candidate rule |
| --- | --- |
| Authorization | Fixed ML-DSA-87, with exactly `m` independent-key signatures and `1 <= m <= n <= 16` |
| Policy | Version, threshold, key count, and the complete sorted list of `n` distinct 64-byte, domain-separated SHA-512 public-key commitments |
| Witness | Complete policy, then exactly `m` increasing indices, 2,592-byte public keys, and 4,627-byte signatures |
| Output commitment | A 32-byte SHA-256 commitment to the complete canonical policy |
| Transaction binding | Domain-separated SHA-512 subhashes and a 64-byte application message; pure ML-DSA with its specified application context |
| Alternate authorization | No elliptic-curve key path, script branch, stateful signature mode, or successful unknown version |

The key-commitment construction is an integration choice requiring review. It avoids transmitting every nonsigning participant's large public key, but adds a hash-binding layer. Its benefit and complexity must be compared with the simpler full-public-key policy in the [cost analysis](costs.md).

## Attacker and required properties

The attacker may observe all on-chain data and shared public keys, control coordinators and network delivery, propose transactions for approval, obtain signatures on approved transactions, interrupt signing, restore stale backups, corrupt some participants, and submit adversarial blocks or witnesses. The attacker may have a cryptanalytically relevant quantum computer. Secure hardware, uncompromised seeds, and correct human approval are not granted to the attacker by assumption; compromise of enough of these defeats the wallet.

The intended properties are:

1. **No elliptic-curve bypass.** Recovering any legacy ECC private key must not satisfy this output's authorization rule.
2. **No signing-slot dependency.** Restoring a correct backup after an aborted, unbroadcast, replaced, or confirmed transaction must not require a record of consumed one-time signing slots.
3. **Transaction and policy binding.** A signature for an approved input and transaction must not authorize a materially different transaction or weaker policy, subject to the specified hash and signature assumptions.
4. **Threshold enforcement.** Each accepted signature must correspond to a distinct committed participant index. Repeating an index or signature cannot count as another participant.
5. **Recovery with the intended quorum.** A 2-of-3 wallet must be recoverable with two surviving signing secrets and authentic complete public policy metadata, without the missing participant's secret.
6. **Bounded verification.** Canonical size checks and an explicit, measured resource budget must bound adversarial verification work. A byte bound alone does not establish this property.

## Cryptographic assumptions and residual limits

**Signature forgery.** The candidate relies on ML-DSA-87's security assumptions and correct FIPS 204 key generation and verification. It introduces lattice assumptions that differ from hash-based signatures. Standardization does not certify this integration or its implementations. A stronger parameter set is not a substitute for implementation review.

**Entropy and derivation.** A Category 5 target requires adequate secret entropy. A future derivation specification must preserve at least 256 bits of independently generated seed entropy for that target; expanding a 128-bit seed into a longer byte string does not add entropy. Derivation must be domain separated and must not rely on secrecy of a legacy ECC private key that the threat model allows an attacker to recover. Existing seed or xpub workflows are not assumed compatible without analysis.

**Message binding.** The candidate replaces the former SHA-256 transaction subhashes and final application digest with SHA-512 constructions. Signing a short digest with a stronger signature would not repair a collision weakness in that digest. Every inner commitment matters, not just the final hash. This change still requires a composition review of the full transaction transcript, context framing and network-domain rules.

**Policy binding.** The output retains a 256-bit SHA-256 commitment. Generic classical collision resistance for that digest is approximately 128 bits: an adversary choosing both policies may seek two policies with the same commitment. Substituting a policy for a particular already-fixed honest output is a different, second-preimage problem. Neither observation demonstrates a practical theft method today. They prevent an unqualified claim that the complete authorization construction supplies 256-bit classical or Category 5 security in every attack model.

**Bitcoin-wide hashes.** Existing transaction identifiers, block commitments and proof-of-work rules remain outside this change. A 64-byte signature message does not enlarge those identifiers or resolve every collision, preimage, mining or network-security question. Any broader claim about Bitcoin's quantum security requires a separate system analysis.

**Multisig independence.** Multiple devices restored from one participant seed are backups, not independent cosigners. Different keys under a common compromised master seed may also fail together. Ordinary `m`-of-`n` signing does not diversify the common signature algorithm, hash family, implementation or supply chain. A diverse hybrid would require a separately analyzed AND construction; an ECC-only or weaker-algorithm OR branch would defeat the intended guarantee.

## Attack and failure matrix

| Attack or failure | Required defense or explicit boundary |
| --- | --- |
| Quantum recovery of an ECC key | No ECC operation can authorize a candidate output; legacy outputs remain exposed under their existing rules |
| Stateful leaf reuse after restoration | No stateful signing mode is accepted; ordinary transaction conflicts remain possible |
| Coordinator substitutes a participant or threshold | Signers authenticate the complete registered policy and recompute its commitment |
| Witness supplies a different public key | Verify its exact canonical encoding and domain-separated key commitment against its indexed policy entry |
| Duplicate participant counted twice | Reject duplicate policy commitments, repeated indices, and nonincreasing index order |
| Destination, amount, fee or input data changed | Bind the required transaction fields and authentic spent-output data; independently verify the display and change policy |
| Change redirected into a weaker output type | Wallet must recognize and authenticate change; no silent fallback when PQ support or metadata is missing |
| Faults, timing or power leakage during signing | Device-specific implementation and fault/side-channel evaluation; statelessness supplies no immunity |
| Malformed signatures or verification flood | Reject cheap structural failures first; charge signature work and test adversarial mempool/block processing |
| Different valid authorization of the same transaction | Do not assume a unique witness or wtxid; legitimate signature randomness or signer subsets may differ |
| Replay on another network or fork | Follow the specified domain; shared genesis and compatible histories can remain replayable |
| Missing policy metadata or too many lost secrets | Explicit recovery failure; no fabricated cosigner, weakened threshold or hidden emergency path |

## Long-term operation

A long-lived wallet needs authenticated backups, address-discovery records, tested restoration and a way to authorize future key or suite migration. Static policy metadata may need updates when receiving-key pools, accounts or participants change. The property is absence of per-signature safety state, not an eternally immutable backup.

The fixed format does not provide script-enforced inheritance, time-delayed recovery or current Lightning constructions. Those features must not be advertised as present. Future migration requires an authorized spend while the existing authorization assumptions still hold; this draft cannot guarantee rescue after a sudden cryptographic break or loss of the required quorum.

Before activation, the proposed witness version has no such protection. Legacy-to-PQ migration, particularly once an attacker can forge legacy authorizations, is a separate security problem covered in the migration analysis. This component neither freezes legacy coins nor identifies a rightful owner after the legacy authorization has been compromised.

## Evidence status

The repository contains design analysis and executable serialization-size accounting. No candidate signing implementation, consensus implementation, adversarial execution campaign or independent human cryptographic audit has been completed. AI-assisted examination of the documents is not independent security validation.

## Primary references

- [NIST FIPS 204](https://csrc.nist.gov/pubs/fips/204/final): ML-DSA specification and current correction notices.
- [NIST SP 800-57 Part 1 Revision 5](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-57pt1r5.pdf): security strength, entropy, hash properties and composed systems.
- [NIST post-quantum security evaluation criteria](https://csrc.nist.gov/Projects/Post-Quantum-Cryptography/Post-Quantum-Cryptography-Standardization/Evaluation-Criteria/Security-%28Evaluation-Criteria%29): security-category interpretation and quantum resource models.
- [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki): witness dispatch and weight accounting.
