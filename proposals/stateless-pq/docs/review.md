<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Review questions and prospective test plan

## Status

Initial discussion draft. There is no assigned BIP, allocated witness version, consensus implementation, cryptographic test vector set, external audit, or activation proposal. The byte calculations have been checked as arithmetic. They do not demonstrate cryptographic correctness or performance.

Prepared with AI assistance. The repository owner is the publication contact; AI-assisted review is not independent security validation.

## Highest-priority review questions

1. **Need for a separate format:** Could an existing SHRINCS or P2MR proposal provide the same authorization and recovery assurances with less consensus complexity?
2. **Cost:** Is the observed transaction-size premium acceptable for any substantial user group? What hardware signing time and memory costs accompany it?
3. **Resource budget:** What exact block and mempool verification limits are safe under worst-case valid and invalid signatures?
4. **Digest design:** Are every serialization, context, domain and transaction commitment unambiguous and appropriate? Are there overlooked replay or malleability interactions?
5. **Recovery:** Can 2-of-3 recovery reconstruct all policy public keys with only two surviving signers, using a clearly specified static backup?
6. **Privacy and capability:** Is revealing the entire key list and giving up script branches an acceptable price for the fixed authorization rule?
7. **Future upgrades:** Is rejecting unknown policy versions worth the resulting need for a separately designed upgrade mechanism?
8. **Baseline selection:** Does exact standardized SLH-DSA provide enough benefit over stateless SHRINCS or other reviewed PQ schemes to justify its larger signatures?

## Implementation gates

These are future work, not completed milestones:

- Resolve the witness-version allocation and prevent conflicts with active proposals.
- Specify and benchmark the missing verification-work budget and relay policy.
- Produce two independent implementations of parsing, digest calculation and verification.
- Provide exact valid and invalid serialization and signature vectors.
- Bind a reviewed key-derivation, descriptor and PSBT format to the candidate.
- Demonstrate single-key and 2-of-3 recovery with independent devices or independently implemented signers.
- Review hardware randomness, secret handling, timing, fault, and display behavior.
- Obtain external cryptographic and Bitcoin consensus review.
- Assess economics and only then consider an activation proposal.

## Prospective negative-test matrix

| Test class | Examples | Required result |
| --- | --- | --- |
| Dispatch | Wrong program length; P2SH wrapper; nonempty scriptSig | Reject under the assigned activated version |
| Policy | Unknown version; wrong length; duplicate or unsorted keys; zero threshold; m>n; n>16 | Reject before signature verification |
| Witness | Extra/missing item; empty signature; 7855/7857-byte signature; appended flag; annex | Reject |
| Signer set | Repeated index; out-of-range index; wrong order; fewer than m valid signatures | Reject |
| Cryptography | Wrong suite; wrong key; wrong context; mutated signature; stateful SHRINCS signature | Reject |
| Transaction binding | Mutate any input amount, outpoint, script, sequence, output, fee, version or locktime | Previously produced signature fails when the committed field changes |
| Input/domain binding | Change current input index, witness version, policy commitment or genesis digest | Previously produced signature fails |
| Restoration | Restore an old backup after unbroadcast signing; use two restored instances | No signing-slot-state requirement; ordinary transaction conflicts remain |
| Multisig recovery | Lose one participant in 2-of-3; recover with authentic complete public policy | Two surviving participants can authorize |
| Policy attack | Coordinator substitutes a weaker threshold, participant or change policy | Signers reject |
| Resource stress | Worst-case malformed witness, valid-looking signature and full block | Enforce calibrated resource limits without an exploitable validation spike |

This matrix describes expected tests. It contains no claim that the tests pass.

## Publication path

The first step is this own-fork public discussion draft. Under [BIP 3](https://github.com/bitcoin/bips/blob/master/bip-0003.md), prior-art research and public technical discussion precede a mature upstream BIP pull request. A dedicated Bitcoin Development Mailing List discussion would be a later communication action. This publication does not send an email, post to Delving Bitcoin, or open a pull request against `bitcoin/bips`.

Only BIP editors assign BIP numbers. Repository inclusion, if it ever occurs, would not itself activate a change or establish Bitcoin community consensus. This draft uses `BIP: ?` and `Assigned: ?` accordingly.

## How to provide useful feedback

When sharing a review of this draft, identify the document, version, exact section, claimed property, counterexample or source, and proposed correction. Failure demonstrations, independent byte accounting and explanations of overlapping prior work are particularly useful. Avoid posting private keys, seed phrases, account information or real-fund test data.
