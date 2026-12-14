<!-- SPDX-License-Identifier: BSD-2-Clause -->

```
BIP: ?
Layer: Consensus (soft fork)
Title: Stateless Post-Quantum Authorization
Authors: Zee-create-614 (GitHub contact; email pending)
Status: Draft
Type: Specification
Assigned: ?
License: BSD-2-Clause
Version: 0.2.0
```

**Research revision dated 2026-12-14.** This is an unnumbered design candidate in the author's fork. It supersedes the v0.1 SLH-DSA-128s candidate. It has no allocated witness version, reference signature implementation, independently reviewed security proof, activation proposal, or completed resource calibration. The rules below are proposed encodings for review, not current Bitcoin consensus. An author contact meeting BIP submission requirements remains necessary before upstream submission.

## Abstract

This candidate introduces a fixed native-witness authorization policy using the unchanged **ML-DSA-87** signature algorithm from FIPS 204. An output commits to a bounded m-of-n policy of public-key identifiers. A spend reveals the complete policy, the m selected public keys, and m signatures. There is no elliptic-curve key path, stateful signature option, script interpreter, hidden recovery branch, or alternate signature suite.

The target is protection of newly created outputs against known quantum attacks on elliptic-curve signatures, combined with restoration from signing secrets and static policy metadata. It is not retroactive protection of legacy coins. Category 5 describes the selected signature primitive; existing 32-byte output commitments and transaction identifiers prevent a claim that the complete Bitcoin system acquires Category 5 protection for every property.

The proposal includes a migration assessment, wallet requirements, algorithm comparisons and executable serialization accounting. It deliberately does not claim that larger signatures become inexpensive, that every existing wallet can implement the design, or that present cryptographic knowledge proves permanent quantum immunity.

## 1. Motivation and security contract

The proposal addresses three separate failures that a signature replacement alone would miss:

1. **Authorization bypass.** A PQ signature cannot protect an output if a distinct elliptic-curve path can spend it independently. The proposed format has only its fixed PQ rule.
2. **Signing-history dependence.** Recovered or cloned devices must not need a record of consumed one-time signing slots to avoid revealing a signing key. ML-DSA has no such slot-allocation requirement. This does not eliminate hardware faults, randomness failures or transaction conflicts.
3. **Unusable costs and recovery.** Full public keys, multisig data, verification work, receiving-policy backups and future spending fees must be included. A smaller signature alone is not an adequate comparison.

SHRINCS already provides a stateless path and static backup recovery. This proposal does not claim otherwise. Its additional restriction is that the new output accepts only a stateless suite, with no lower-fee stateful alternative inside that output. It cannot prevent users selecting cheaper legacy formats elsewhere. See [the design rationale](docs/proposal.md) and [signature decision record](docs/signature-choice.md).

## 2. Candidate scope and reasons for rejection

The candidate supports independent-key m-of-n authorization, initially with `1 <= m <= n <= 16`. It does not implement compact threshold signatures, aggregation, general contracts, Lightning channel scripts, or timelocked recovery policies. Ordinary transaction locktime and sequence semantics remain unchanged; the fixed authorization policy adds no script-enforced recovery conditions.

A separately reviewed, strictly registered P2MR construction may provide adequate wallet guarantees with less consensus machinery. This is a required comparison, not a dismissed alternative. If it meets the same recovery and authorization requirements more simply, the appropriate outcome may be to amend existing work instead of introducing this output type.

## 3. Conventions

`SHA256` and `SHA512` return 32 and 64 raw bytes respectively. Define domain-separated hashes:

```
T256(tag, x) = SHA256(SHA256(ASCII(tag)) || SHA256(ASCII(tag)) || x)
T512(tag, x) = SHA512(SHA512(ASCII(tag)) || SHA512(ASCII(tag)) || x)
```

Tags have no terminating zero byte. `||` means concatenation. `CompactSize` means Bitcoin's minimally encoded integer format. `u8`, `u32le`, and `u64le` have their ordinary unsigned meanings. Transaction version uses its existing four-byte little-endian wire representation. Outpoints use wire-order bytes, not display-order hexadecimal transaction IDs.

Extending the tagged-hash pattern to SHA-512 is a candidate protocol choice, not a pre-existing Bitcoin standard. Its exact tags and construction require cross-implementation vectors and review.

## 4. Cryptographic suite and interface

The only accepted suite is **ML-DSA-87 under FIPS 204**, with an exactly 2,592-byte public key and 4,627-byte signature. Parameters, signature encoding and verification checks are not modified. No truncation, alternative lattice dimension, legacy Dilithium encoding, ASN.1 wrapper or appended sighash byte is accepted.

Verification uses the **pure ML-DSA external interface** on the 64-byte application message `M` defined in Section 8, with the exact ASCII context:

```
bitcoin/stateless-pq/mldsa87/v0
```

The interface performs FIPS context framing once. This is not `HashML-DSA`, and callers must not manually add that framing twice. In FIPS terminology the internal message representative is public-key-dependent: `tr = SHAKE256(pk, 64)` and `mu = SHAKE256(tr || M_prime, 64)`, with output lengths expressed here in bytes. An arbitrary 64-byte transaction digest is not interchangeable with `mu`.

The implementation specification must pin the applicable FIPS edition, resolve published errata, and demonstrate identical acceptance across independent implementations before deployment. Standardization of the primitive does not certify this protocol integration.

## 5. Output identification

Let `W` be a future, explicitly allocated, currently unassigned witness version. No value is reserved by this document. After activation, the recognized native witness form is:

```
OP_W PUSH32 program
```

`program` is exactly 32 bytes. For recognized version-W witness programs, other program lengths are invalid. `scriptSig` must be empty; P2SH-wrapped version-W witness spends are invalid. Dispatch applies only to recognized BIP 141 witness programs, not arbitrary scripts beginning with an opcode of the same value.

There is no elliptic-curve output point. This format also is not BIP 360's script tree. Its parser accepts only the policy in Section 6. Existing witness versions retain their own rules.

BIP 141 limits witness programs to 2–40 bytes. Consequently, replacing this program with a 64-byte SHA-512 root is not a drop-in soft-fork change to the existing witness envelope. This candidate keeps the 32-byte root and explicitly describes its limits rather than concealing them behind a Category 5 signature label.

## 6. Canonical policy and key commitments

For each exact FIPS public-key byte string `pk`, define:

```
key_id = T512("Bitcoin/StatelessPQ/MLDSA87/Key/v0", pk)
```

The policy is:

| Field | Encoding | Constraint |
| --- | --- | --- |
| `policy_version` | u8 | Exactly zero |
| `m` | u8 | Required number of signatures |
| `n` | u8 | Total participants |
| `key_ids` | n consecutive 64-byte values | Strictly increasing lexicographic byte order |

`1 <= m <= n <= 16`. Policy length is exactly `3 + 64*n`; duplicate identifiers or extra bytes are invalid. The output commits as follows:

```
program = T256("Bitcoin/StatelessPQ/MLDSA87/Policy/v0", policy)
```

The entire policy is revealed on spending. Exactly m full public keys are revealed, avoiding publication of unused lattice public keys. This optimization adds explicit key-binding assumptions and must be compared with the simpler full-key-list baseline. It is not signature aggregation. Distinct public identifiers do not establish independent human ownership or independently generated secrets.

## 7. Witness layout

The stack contains exactly `1 + 3*m` items:

```
[policy, index_0, public_key_0, signature_0,
         ...,
         index_(m-1), public_key_(m-1), signature_(m-1)]
```

Each index is exactly one byte, strictly greater than the preceding index, and less than n. Each public key is exactly 2,592 bytes. Each signature is exactly 4,627 bytes. For every selected index i, the tagged public-key hash must equal `key_ids[i]`. A spend includes exactly m signatures, not at least m; the wallet selects its participants before constructing the witness.

There is no annex, signature flag, empty placeholder, extra script, control block, unknown algorithm marker or unused trailing item. The native witness parser handles these large items directly; it does not pass them to existing Tapscript operations or implicitly waive the 520-byte limit for other output types.

## 8. Transaction authorization message

Only an all-inputs, all-outputs mode is specified. `ANYONECANPAY`, `SINGLE`, `NONE`, script execution position and optional annex commitments do not exist in this version.

Define the following 64-byte subhashes. Every tag begins with the exact prefix `Bitcoin/StatelessPQ/MLDSA87/` and ends with `/v0`.

| Name | Tag suffix before `/v0` | T512 input |
| --- | --- | --- |
| `H_prevouts` | `Prevouts` | All input outpoints: 32 wire-order txid bytes plus u32le output index each |
| `H_amounts` | `Amounts` | All spent-output amounts, u64le each |
| `H_scripts` | `Scripts` | All spent-output scriptPubKeys, each prefixed by CompactSize length |
| `H_sequences` | `Sequences` | All input sequences, u32le each |
| `H_outputs` | `Outputs` | All outputs: u64le value plus CompactSize-prefixed scriptPubKey each |
| `H_policy` | `PolicyBinding` | The complete canonical policy bytes |

All concatenations follow transaction order. Authentic spent-output amounts and scripts come from the validated UTXO data. Ordinary validity rules still enforce amount bounds, absence of double spends, locktime and sequence conditions.

`genesis_digest` is SHA256(SHA256(serialized genesis block header)), using raw digest-byte order. It is a domain input; networks or forks sharing a genesis can still share this domain.

Concatenate `SigMsg` in exactly this order:

| Field | Encoding |
| --- | --- |
| Epoch | u8 zero |
| Witness version | u8 numeric W, not the script opcode |
| Genesis digest | 32 bytes |
| Transaction version | Four ordinary wire bytes |
| Transaction locktime | u32le |
| Input count | CompactSize |
| Output count | CompactSize |
| `H_prevouts`, `H_amounts`, `H_scripts`, `H_sequences`, `H_outputs` | Five 64-byte values in that order |
| Current input index | u32le, zero-based and less than input count |
| Spent output's program for the current input | 32 bytes |
| `H_policy` | 64 bytes |

Then:

```
M = T512("Bitcoin/StatelessPQ/MLDSA87/SigHash/v0", SigMsg)
```

Every selected participant signs M using the interface in Section 4. FIPS internal public-key binding still makes each participant's `mu` different. Changing a committed input, destination, amount, fee, sequence, locktime, policy or input position invalidates existing authorization, assuming the specified primitives remain secure.

Both the final message and its new component hashes are 64 bytes. Merely hashing existing 32-byte component digests into a wider result would not restore their collision strength. FIPS 204 Section 5.4 requires adequate collision and second-preimage strength when an application prehashes content. This new digest follows that requirement, but requires its own Bitcoin integration review and vectors; it is not BIP 341's `TapSighash`.

## 9. Validation and resource bounds

After ordinary UTXO and transaction checks, an activated version-W verifier must:

1. Check native form, exact program length and empty scriptSig.
2. Bound and parse the policy; reject invalid version, threshold, length, ordering or duplicate identifiers.
3. Check the exact witness item count, lengths and increasing selected indices.
4. Recompute the policy commitment and selected public-key identifiers. Reject unless the computed policy commitment equals the spent output's program and each computed key identifier equals the policy entry selected by its index.
5. Charge all required signature work under a deployment's specified consensus and relay budgets before expensive verification.
6. Construct the transaction subhashes, policy binding and M; cache only transaction-wide data under a correct transaction/UTXO cache key.
7. Apply all FIPS 204 verification checks to each selected signature. Every required verification must succeed.

Unknown policy versions fail closed. The verifier never interprets a key by length as an elliptic-curve key, and never substitutes another suite if ML-DSA verification fails.

The candidate retains ordinary block-weight accounting. There is no additional witness discount. Policy length is at most 1,027 bytes, witness item count at most 49, and the largest candidate input witness is 116,663 serialized bytes. The [size model](analysis/cost_model.py) derives those figures using synthetic data.

Each check requires at least 7,227 bytes for its indexed key/signature items plus one distinct 64-byte policy identifier. Thus the 4,000,000-WU block limit alone gives a loose upper bound of `floor(4000000/7291) = 548` checks. Other data reduce achievable counts. This is a structural byte bound, not evidence that 548 adversarial checks are acceptable on all nodes.

**The calibrated verification-work budget, mempool charging rules and implementation-specific memory limits remain deployment blockers.** They must be fixed numerically after worst-case measurements on specified hardware. No invented CPU timing is used to select a constant. Digest construction must also avoid repeatedly hashing the full transaction for every signer or input, and adversarial cache misses must be included in testing.

## 10. Wallet requirements

The wallet profile requires correctly generated signing material with at least 256 bits of entropy for the intended signature target. A legacy elliptic-curve secret or exposed xpub-derived account secret must not become the sole source of supposedly new PQ protection. A fixed reviewed derivation specification remains necessary for seed-based interoperability.

Wallets should implement the standard's hedged signing mode and explicitly handle randomness failures. The deterministic FIPS variant does not change consensus verification, but it requires a separate hardware-security assessment; it must not be an undocumented fallback after RNG failure.

A signing device must independently validate the policy, recipients, amounts, fee and change. It must not trust a host-provided digest or external `mu` without validating the transaction it represents. Change must be checked against the registered policy; an ECC-only change address is a security downgrade, even if the input was PQ protected.

Restoration requires surviving secrets plus authentic static policy and derivation metadata, including all n key identifiers. It must work after unbroadcast signatures, aborted sessions and restoration on another device without a consumed-leaf counter. Ordinary transaction conflicts and discovery history remain separate matters. See [recovery requirements](docs/recovery.md).

## 11. Migration, compatibility and future changes

Owners must spend legacy coins into an activated PQ output while the legacy authorization remains secure. Long-exposed keys, reused addresses, public account keys and signing-time exposure create different risks. No software update silently replaces the spending conditions of existing UTXOs. See [the migration plan](docs/migration.md).

The intended consensus mechanism restricts a previously unassigned witness version. Before activation its proposed signatures have no such consensus protection; experimental addresses must not be funded. After activation the new restrictions would apply to version-W spends, including previously created outputs unless a future deployment specification says otherwise.

This proposal does not freeze or confiscate legacy coins. It does not promise recovery after an attacker already has an equally valid legacy private key. A migration or sunset rule affecting old output types is a separate consensus and policy proposal.

Future suite rotation requires a separately activated compatible format and an authorized transfer while the old scheme remains secure. Because unknown versions are rejected here, making them valid later is not automatically a soft fork. There is no promise of a permanently upgradeable address or an ECC emergency exit.

## 12. Security limits and evidence

ML-DSA relies on lattice assumptions, implementation correctness and adequate entropy. Independent-key multisig tolerates some individual key compromises; it does not protect against a common break of ML-DSA. A lattice-and-hash AND construction is an alternative research direction with large costs, not an implicit feature of this candidate.

The 32-byte policy commitment has different collision and fixed-target preimage properties. It is not correct to equate finding any colliding policy pair with stealing from an arbitrary existing output. It is equally incorrect to claim Category 5 collision binding for that root. Existing transaction IDs, proof of work, relay, wallet software and other Bitcoin components retain their own assumptions. The [threat model](docs/threat-model.md) states the boundaries explicitly.

Measured evidence currently consists only of serialization and arithmetic checks. There are no implemented signature-verification, consensus, cross-vendor recovery or adversarial timing results for this candidate. The [review gates](docs/review.md) specify what must be demonstrated and what findings would reject the design.

## References

1. [NIST FIPS 204, ML-DSA](https://nvlpubs.nist.gov/nistpubs/fips/nist.fips.204.pdf), Sections 3, 4, 5.4 and Algorithms 2–3, 7–8; [publication and potential updates](https://csrc.nist.gov/pubs/fips/204/final).
2. [NIST FIPS 205, SLH-DSA](https://csrc.nist.gov/pubs/fips/205/final).
3. [BIP 141, Segregated Witness](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki).
4. [BIP 340, Schnorr signatures](https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki) and [BIP 341, Taproot](https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki).
5. [BIP 360, P2MR](https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki).
6. [BIP 32, hierarchical deterministic wallets](https://github.com/bitcoin/bips/blob/master/bip-0032.mediawiki).
7. [SHRINCS specification](https://github.com/SHRINCS/shrincs-bip/blob/main/SHRINCS.md) and [state management](https://github.com/SHRINCS/shrincs-bip/blob/main/docs/state.md).
8. [NIST post-quantum security evaluation](https://csrc.nist.gov/Projects/Post-Quantum-Cryptography/Post-Quantum-Cryptography-Standardization/Evaluation-Criteria/Security-%28Evaluation-Criteria%29).
9. [Existing ML-DSA-65 P2MR draft](https://github.com/bitcoin/bips/pull/2398) and [PQDESC draft](https://github.com/bitcoin/bips/pull/2409).
10. [BIP 3, proposal process](https://github.com/bitcoin/bips/blob/master/bip-0003.md).

## Changelog and copyright

- 0.2.0 (2026-12-14): Replace the SLH-128s baseline with a reasoned ML-DSA-87 candidate; add selected-key commitments, 512-bit transaction binding, explicit migration scope, comparative serialization tooling, and review/stop conditions. Preserve the initial draft in Git history.
- 0.1.0 (2026-12-13): Initial fixed-policy SLH-DSA-128s discussion draft.

BSD-2-Clause; see [LICENSE](LICENSE). Prepared with AI assistance. No independent human cryptographic audit or endorsement by named researchers, standards bodies or Bitcoin maintainers is implied.
