<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Recovery and multisig requirements

These are design requirements for future wallet integration, not a claim that any existing wallet implements the proposal. No descriptor spelling, derivation path, or PSBT field number is allocated here. Relevant prior work is [PQDESC](https://github.com/bitcoin/bips/pull/2409), itself an evolving draft.

## Recovery contract

A conforming implementation should be able to restore authorization capability from the required secrets and static policy metadata without retrieving the original device's one-time signing-slot history. Lost transaction history may complicate discovery, balance display, or prevention of conflicting transactions; it must not make an otherwise correct stateless signature cryptographically unsafe.

This is not a seed-only promise. A multisig seed identifies one participant's secret material, not the complete spending policy or the other participants' keys.

## Necessary information

The eventual recovery format must identify, unambiguously:

- Network and the intended activated output type, including the assigned witness version.
- Cryptographic suite, policy version, threshold, and complete participant set.
- The canonical key order, with a mapping to human-recognizable signer identities.
- Exact private-key derivation rules and their version, account/branch/index information, and domain separation.
- The public-key material or derivation/precomputation records necessary to reconstruct each historical policy.
- Address-discovery conventions, including how unused precomputed receiving policies are identified.
- Integrity information that allows a signer to detect substitution of policy metadata.

This list describes required semantics. It is not a wire-format definition or an assignment of PSBT fields.

## Static metadata is not necessarily a small universal file

Hash-based keys do not automatically inherit BIP 32's public child derivation. A watch-only coordinator may need a precomputed pool of participant public keys or interaction with signers to prepare receiving policies. Recovery must explain how all cosigner keys for each policy are recovered, including when one participant is permanently unavailable.

In particular, a 2-of-3 wallet must not accidentally require all three secret seeds to reconstruct the public policy needed by the two surviving signers. Complete public policy records or a separately specified mechanism must solve this before implementation can claim fault-tolerant recovery.

New accounts or new participants can require updates to static wallet metadata. The claimed benefit is absence of a counter that must be updated after every signature; it is not a promise that a wallet's entire backup is immutable forever.

## Signing and policy registration

Each signing device should independently establish the intended policy and verify its commitment before approving a spend. A coordinator's assertion that an output is "post-quantum" is insufficient.

The signer must verify recipients, amounts, total fee, all input data required by the digest, and change classification. It must reject policy substitution, threshold reduction, substituted cosigner keys, a different suite, or a different output format. A lower threshold cannot be accepted merely because its keys look familiar.

The proposed ALL-only digest commits to every input's amount and script and every output. A coordinator must supply those data. Independent UTXO verification and signer UI design remain necessary; a signature algorithm does not provide them.

## Independent-key multisig

The candidate is ordinary m-of-n authorization using m complete signatures. It is not a compact threshold-signature or aggregation protocol.

Keys must be distinct under the consensus encoding. Actual independence remains an operational requirement: two devices restored from the same participant seed are backups of one participant, not two independent cosigners. Distinct keys derived from a single compromised master secret may also fail together.

The full key list remains available during recovery so that the policy commitment can be reconstructed. A signer must not silently replace a missing participant with a new key inside an existing output; changing the policy requires a valid spend into a new output.

## Restoring a participant

A future interoperable recovery procedure should:

1. Restore the participant's secret material using the specified derivation and suite.
2. Import and authenticate the required public policy records.
3. Recompute the relevant keys, sorted policy bytes, and output commitments.
4. Discover UTXOs under the documented receiving/change conventions.
5. Verify the intended destination and fee on each participating signer.
6. Produce a fresh stateless signature for the replacement transaction.

The procedure must remain valid after an unbroadcast prior signature, an aborted signing session, or restoration on a second device. These situations may cause transaction conflicts, but must not introduce one-time-slot reuse in the selected signature suite.

## Required future interoperability tests

| Scenario | Required outcome |
| --- | --- |
| Original device destroyed; correct secrets and public policy available | Reconstruct the same policy and authorize a spend |
| Old backup restored after an unbroadcast signature | Sign without needing a consumed-slot counter |
| Two restored copies of one participant sign different transactions | Both signatures verify individually; normal double-spend rules still apply |
| One participant lost in 2-of-3 | Two remaining participants can reconstruct the complete policy and sign |
| Cosigner public record missing | Explicit incomplete recovery; no guessed policy or false success |
| Coordinator supplies a weaker policy | Signers reject the substitution |
| RBF transaction changes outputs or fee | Prior signatures fail for the modified digest; new signatures are required |
| Device firmware cannot support the suite within safe resources | Clear lack of support; no downgrade to another authorization mode |

These tests are planned, not executed. Existing Jade, Trezor, Ledger, or other hardware-wallet compatibility has not been established.

## Remaining risks

Recovery is still impossible if too many signing secrets or necessary public policy records are lost. Statelessness does not defend stolen seeds, malicious firmware, false transaction displays, insecure randomness, or signing the attacker's destination. The fixed format also offers no alternate inheritance or time-delayed recovery branch. Such functionality would require another explicitly analyzed design.
