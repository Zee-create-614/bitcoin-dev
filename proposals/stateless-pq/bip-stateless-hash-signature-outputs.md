<!-- SPDX-License-Identifier: BSD-2-Clause -->

```
BIP: ?
Layer: Consensus (soft fork)
Title: Stateless Hash-Signature Outputs
Authors: Zee-create-614 (GitHub contact; email pending)
Status: Draft
Type: Specification
Assigned: ?
License: BSD-2-Clause
Version: 0.1.0
```

**Own-repository discussion draft, dated 2026-12-13.** This is BIP-style formatting, not a claim of upstream submission or compliance with every submission requirement. A genuine public author-contact address must be supplied before an upstream submission; none is invented here. The proposed witness version and deployment parameters are unassigned. Normative terms below describe candidate rules for review, not current Bitcoin consensus.

## Abstract

This document proposes a native witness output with fixed threshold authorization using SLH-DSA-SHA2-128s, the stateless hash-based signature scheme specified in FIPS 205. A 32-byte witness program commits to an entire canonical policy containing a threshold and a bounded list of public keys. Spending reveals that policy and the required distinct signatures. There is no elliptic-curve key path, script tree, stateful signature mode, or alternate recovery branch.

The objective is to remove persistent signing-slot state from transaction authorization while preserving independent-key multisig and recovery from secret material plus necessary static policy information. The candidate intentionally sacrifices script generality and has large signatures. It does not introduce a new signature algorithm, establish economic superiority, or solve migration of legacy outputs.

## Motivation

Stateful hash-based signatures require careful prevention of one-time-key reuse. Backups, multiple signing devices, interrupted operations, and transactions that were signed but never confirmed complicate that requirement [2,3]. SHRINCS addresses uncertain state by also offering stateless signing [4]; that existing capability is acknowledged.

A wallet preference for stateless signing does not by itself constrain what an output's verifier accepts. Similarly, a post-quantum script inside a container with a separate ECC-only spending path does not make every possible authorization post-quantum. This candidate makes the restriction a property of one output format. It does not prevent users from choosing other output types with different trade-offs.

The intended review question is whether that narrow operational contract justifies its costs compared with a restricted profile of an existing proposal.

## Scope and readiness

This draft specifies the core candidate encoding and authorization rule. It is not deployment-ready. The following are required before a complete implementation proposal:

- Assignment of an available witness version and reconciliation with other proposed witness upgrades.
- A measured, explicit block-wide verification-work limit and relay policy.
- Independent review of the transaction digest and FIPS interface.
- Reference implementation, known-answer and negative test vectors, and cross-implementation agreement.
- Interoperable key derivation, descriptors, PSBT transport, and recovery formats.
- A separately reviewed activation proposal.

No software support, hardware-wallet compatibility, or activation date is asserted.

## Specification

### 1. Conventions and cryptographic suite

`SHA256(x)` returns the 32 raw digest bytes. `TaggedHash(t, x)` means `SHA256(SHA256(ASCII(t)) || SHA256(ASCII(t)) || x)`, following the tagged-hash construction used by BIP 340 [5]. The ASCII tag has no terminating zero byte. `||` denotes byte concatenation.

`CompactSize` is Bitcoin's canonical, minimally encoded length/count serialization. `u8`, `u32le`, and `u64le` denote unsigned integers of the indicated width; a transaction's signed version is serialized as its normal four little-endian bytes. Outpoints use normal Bitcoin wire serialization, not display-order transaction-id text.

The only accepted suite in policy version zero is **SLH-DSA-SHA2-128s, with all FIPS 205 parameters unchanged** [1]. The public key is 32 bytes and a signature is exactly 7,856 bytes. Pure SLH-DSA verification is used, with the application message and context defined below. HashSLH-DSA is not used. There is no signature-truncation or alternative-parameter mode.

The standard's target is NIST security category 1. This is not a claim of 128-bit quantum security. Its analysis assumes at most 2^64 signatures per key pair; statelessness is not an unlimited mathematical signing budget [1].

### 2. Output identification

Let `W` denote a future, explicitly assigned witness version from the available version space. `W` remains symbolic in this draft. No particular version number, address prefix, or activation is allocated by this repository.

After activation, a native output of the form `OP_W PUSH32 program` is interpreted under these rules. Dispatch applies only to syntactically recognized witness programs under BIP 141; arbitrary scripts beginning with `OP_W` are not automatically covered. `program` is exactly 32 bytes. For recognized version-`W` witness programs, any other program length is invalid. The spending input's scriptSig MUST be empty. P2SH-wrapped version-`W` witness programs MUST be rejected.

This candidate is not a Taproot output and has no elliptic-curve output key. It is not a P2MR script tree. It has its own fixed-format witness parser. Existing validation for other witness versions is unchanged by the candidate.

### 3. Canonical policy

The policy is serialized as:

| Field | Encoding | Condition |
| --- | --- | --- |
| `policy_version` | 1 byte | Exactly `0x00` |
| `m` | 1 byte | Required number of signatures |
| `n` | 1 byte | Number of public keys |
| `keys` | `n * 32` bytes | FIPS 205 public keys, in strictly increasing lexicographic byte order |

`1 <= m <= n <= 16`. Duplicate public-key byte strings are invalid. Policy length MUST equal `3 + 32*n` exactly. No additional bytes, fields, branches, algorithms, or extension tags are accepted.

The output commitment is:

```
program = TaggedHash("Bitcoin/StatelessPQ/Policy/v0", policy)
```

The full policy is revealed on spending and all keys are committed, including keys that do not sign. Distinct encodings do not establish independent ownership or independent seed generation; wallet policy registration must address that operational property.

### 4. Witness layout

The witness stack consists of exactly `1 + 2*m` items:

```
[policy, index_0, signature_0, ..., index_(m-1), signature_(m-1)]
```

Each `index_j` is exactly one byte, interpreted as an unsigned index into the sorted key list. Indices MUST be in strictly increasing order and each MUST be less than `n`. Each `signature_j` is exactly 7,856 bytes. The policy MUST pass Section 3 and match the output commitment.

No empty signature placeholders, appended sighash bytes, annex, trailing witness items, script, control block, or alternative path are accepted. An input with more than `m` signatures is invalid; a wallet chooses exactly `m` eligible signers.

The 7,856-byte items are parsed directly by this proposed witness interpreter. They are not passed to existing Tapscript opcodes. No change to the existing 520-byte script stack-element limit is implied [7].

### 5. Transaction commitment

Only an all-inputs, all-outputs signing mode is defined. There is no `ANYONECANPAY`, `SINGLE`, `NONE`, or selectable sighash flag in version zero.

Let:

- `genesis_digest` be `SHA256(SHA256(serialized genesis block header))`, in raw digest-byte order. This is a network-domain input, not a guarantee of separation between forks or custom networks that share a genesis.
- `H_prevouts` be SHA256 of all input outpoints concatenated in transaction order. Each outpoint is 32 wire-order transaction-id bytes followed by its `u32le` output index.
- `H_amounts` be SHA256 of all spent-output amounts, each serialized as `u64le`, in input order. Amount validity is also enforced by ordinary transaction validation.
- `H_scripts` be SHA256 of all spent-output scriptPubKeys, each serialized as `CompactSize(length) || scriptPubKey`, in input order.
- `H_sequences` be SHA256 of all input sequences as `u32le`, in input order.
- `H_outputs` be SHA256 of all transaction outputs in order, each encoded as `u64le(value) || CompactSize(script_length) || scriptPubKey`.

Construct `SigMsg` by concatenating the following fields in this exact order:

| Field | Bytes/encoding |
| --- | --- |
| Epoch | One byte `0x00` |
| Witness version | One byte with the assigned numeric value of `W`, not its script opcode |
| Network domain | `genesis_digest`, 32 bytes |
| Transaction version | 4 bytes, normal little-endian transaction serialization |
| Transaction locktime | `u32le` |
| Input count | Canonical `CompactSize` |
| Output count | Canonical `CompactSize` |
| Input outpoints digest | `H_prevouts`, 32 bytes |
| Spent amounts digest | `H_amounts`, 32 bytes |
| Spent scripts digest | `H_scripts`, 32 bytes |
| Input sequences digest | `H_sequences`, 32 bytes |
| Transaction outputs digest | `H_outputs`, 32 bytes |
| Current input index | `u32le`, zero-based, less than input count |
| Current policy commitment | `program`, 32 bytes |

The application message is:

```
M = TaggedHash("Bitcoin/StatelessPQ/SigHash/v0", SigMsg)
```

The FIPS 205 application context is the exact ASCII byte string `bitcoin/stateless-pq/v0`, with no terminating zero byte. A signer uses the **pure SLH-DSA interface** to sign the 32-byte `M` with this context. The FIPS interface performs its own prescribed context framing; implementations MUST NOT add that framing a second time. Verifiers use the corresponding pure verification interface.

Every selected key signs the same `M` for a given input. Signatures for another input, changed output, changed fee, changed policy, changed input sequence, or another supported domain MUST fail unless the relevant cryptographic assumption fails. The inclusion of all spent amounts and scripts follows the motivation for those commitments in BIP 341, but the digest here is a new candidate and is not BIP 341's `TapSighash` [6].

The same message can have multiple valid signatures under a public key. Security concerns authorization of the committed transaction; this proposal does not claim strong unforgeability or universal witness non-malleability. This does not permit noncanonical encodings or alternate signature lengths.

### 6. Verification

After ordinary transaction validity checks and recognizing activated native version `W`, the validator MUST:

1. Check program length, native form, and empty scriptSig.
2. Parse witness and policy canonically; reject all size, count, version, ordering, and range failures before expensive signature work.
3. Recompute the policy commitment and compare it with `program`.
4. Account for all `m` required SLH-DSA checks under the deployment's explicitly specified block-work budget.
5. Obtain the authentic spent-output data for every input and calculate `M` once for the current input, sharing transaction-level hashes where safe.
6. Verify each of the `m` signatures under its indexed public key using the fixed FIPS 205 suite and context.
7. Accept this input only if every required signature verifies.

There is no success rule for an unknown policy version or algorithm. Unknown or malformed data fails closed. The parser MUST NOT dispatch by public-key length to BIP 340: the output version and policy explicitly select the suite.

### 7. Resource accounting and unresolved deployment constants

The proposed byte accounting keeps the existing block-weight model: base bytes count four weight units and witness bytes count one. No new witness discount or block-size increase is proposed.

Policy length is at most 515 bytes. A single input has at most 16 verifications and 126,295 serialized witness bytes, excluding transaction marker/flag. The existing 4,000,000-WU block bound permits at most 506 authorization checks by counting each mandatory signature/index pair and its distinct 32-byte policy key. This conservative structural bound ignores other required overhead and is not a claim of achievable capacity or acceptable validation cost. See the [full derivation](docs/costs.md).

**A numeric block-wide verification-work budget is not yet specified.** Selecting and justifying it is a deployment blocker. A follow-up must define whether checks are charged per input, per transaction and/or per block, account for malformed and worst-case valid signatures, handle mempool admission and repeated validation, and benchmark supported hardware. The implementation must not infer a safe CPU budget from byte size alone.

This unresolved limit, together with symbolic `W`, means this is a reviewable core design rather than a complete consensus implementation specification.

### 8. Wallet and recovery requirements

Wallet integration MUST preserve the suite, policy version, complete key set, threshold, ordering, and enough derivation or private-key information to reproduce all necessary signing keys. A seed alone does not promise reconstruction of a multisig wallet.

No backup or wallet restoration procedure may require a history of consumed one-time signing slots to preserve signing security. Multiple correctly implemented restored instances may sign different messages without a stateful leaf-reuse failure; they can still create conflicting transactions or expose keys through other defects.

This document does not allocate descriptor syntax, PSBT field numbers, or derivation paths. It defers those interoperability choices to existing work such as PQDESC [8] and a separately reviewed binding to this output format. Detailed requirements are in [Recovery and multisig](docs/recovery.md).

## Rationale

The fixed format allows an observer to check the whole authorization policy on spending. It avoids a hidden ECC-only branch, permissive unknown leaf, or script operation that bypasses signatures. That restriction is the main design choice; it also removes useful script capabilities.

Using an unchanged standardized suite establishes a clear comparison baseline. It does not certify this Bitcoin integration, choose the best possible scheme, or imply the signature implementation is secure. Its signatures are larger than stateless SHRINCS, a cost this draft explicitly accepts for evaluation.

Changing this candidate to admit unknown versions as success would undermine its fixed authorization contract. Conversely, rejecting unknown versions has an upgrade cost: later making a previously invalid policy version valid under the same `W` would relax these consensus rules and is **not automatically a soft fork**. A new suite may require a separately allocated witness version or another separately analyzed mechanism. This document promises no cost-free cryptographic agility.

## Backward compatibility and deployment

The intended mechanism would restrict a previously unassigned witness version through a future soft fork, subject to compatibility analysis and allocation. Before activation, unknown witness versions have no such signature protection under existing consensus. **Do not fund an output based on this draft.** Relay refusal is not protection against a miner including an otherwise consensus-valid spend.

This candidate does not alter the rules of existing, already-defined output types, Bitcoin's proof of work, or the block subsidy. Version-`W` spending restrictions would apply after activation, including to outputs created before activation, unless a future deployment specification explicitly defines otherwise. Owners of legacy outputs would need a transaction to move value into the activated format. This proposal cannot retroactively protect keys already exposed by legacy outputs or recover coins already stolen. It includes no legacy-coin freeze or forced migration.

Activation mechanism, dates, deployment thresholds, implementation support, and resource limits remain out of scope until the design is reviewed.

## Security considerations

The expected protection is conditional on the security of SLH-DSA-SHA2-128s, the relevant hash commitments, correct key generation and implementation, and honest verification of transaction intent by signers. It is not a claim that quantum computers cannot threaten any part of Bitcoin.

Multisig improves tolerance of some independent key compromises, not failure of the common cryptographic suite. The fixed policy has no classical hedge against a defect in SLH-DSA. Adding a required classical signature could be evaluated separately; an alternative classical-only route would not meet this draft's authorization objective.

Malicious coordinators, phishing, seed theft, hardware faults, side channels, insecure randomness, lost policy metadata, malicious firmware, and supply-chain compromise remain relevant. So do denial of service, signature malleability analysis, transaction-level replay on networks sharing a domain, and signer display accuracy. See [Threat model](docs/threat-model.md).

## Reference implementation and test vectors

None are included. The [review and test plan](docs/review.md) lists the required future evidence. Serialization-size calculations are not cryptographic test vectors, execution benchmarks, or a security audit.

## Changelog

- 0.1.0 (2026-12-13): Initial unnumbered discussion draft; fixed-policy candidate, explicit recovery requirements, transaction-size arithmetic, related work, and unresolved deployment requirements.

## References

1. [NIST FIPS 205](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.205.pdf), especially pure interface, SHA2 parameter definitions, and Table 2.
2. [NIST SP 800-208 announcement](https://csrc.nist.gov/News/2020/stateful-hash-based-signature-schemes-sp-800-208).
3. [RFC 10033: Hash-Based Signatures: State and Backup Management](https://www.rfc-editor.org/rfc/rfc10033.html).
4. [SHRINCS BIP draft, bitcoin/bips PR 2407](https://github.com/bitcoin/bips/pull/2407) and [state-management guide](https://github.com/SHRINCS/shrincs-bip/blob/main/docs/state.md).
5. [BIP 340](https://github.com/bitcoin/bips/blob/master/bip-0340.mediawiki).
6. [BIP 341](https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki).
7. [BIP 342](https://github.com/bitcoin/bips/blob/master/bip-0342.mediawiki).
8. [PQDESC, bitcoin/bips PR 2409](https://github.com/bitcoin/bips/pull/2409).
9. [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki).
10. [BIP 3: Updated BIP Process](https://github.com/bitcoin/bips/blob/master/bip-0003.md).

## Copyright

This document is licensed under the BSD-2-Clause license; see [LICENSE](LICENSE).
