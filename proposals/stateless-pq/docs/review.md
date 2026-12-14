<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Review plan, acceptance gates and stop conditions

Version 0.2.0 · 2026-12-14 · Research and design draft

## Current status

This revision is a candidate for technical discussion. It has no assigned BIP number, allocated witness version, activation plan, measured verification-work budget or production implementation. Executable serialization-size calculations establish byte costs under stated assumptions. They do not test cryptography, consensus behavior, hardware compatibility or real-world recovery.

The documents were prepared and examined with AI assistance. Independent human cryptographic and Bitcoin consensus review has not occurred. Review claims must identify who reviewed what, the exact revision and the method used.

## Decisions reviewers should challenge first

| Decision | Question that must be answered |
| --- | --- |
| New fixed output type | Does its enforceable stateless-only authorization rule justify a new parser and witness allocation compared with a tightly registered P2MR profile? |
| ML-DSA-87 primary candidate | Do Category 5 signature parameters, mature implementations and total witness costs justify its lattice assumptions for this use? |
| Hash commitments to participant keys | Does the saved multisig public-key data justify the additional binding, parsing and recovery rules compared with the full-key baseline? |
| 32-byte output commitment | Are its chosen-policy collision and targeted-substitution properties acceptable for the exact stated threat model? |
| SHA-512 transaction transcript | Are all fields, inner hashes, domains and the pure ML-DSA interface correct and unambiguous? |
| Fixed policy with no script branches | Are lost script functionality, privacy effects and future migration constraints acceptable for the target wallet use? |
| Ordinary independent-key multisig | Can users restore and safely operate it across independent implementations without all original devices? |
| Fee and capacity costs | Is the measured cost usable without shifting unaccounted work, bandwidth or storage to other participants? |

A useful review may recommend a different primitive, a simpler policy, integration into an existing proposal, or retirement of this candidate. A different title and independently written text do not establish novelty.

## Evidence required before implementation or deployment claims

### 1. Freeze an auditable specification baseline

Record the exact document revision, upstream standards, relevant correction notices, source commits and all serialization domains. The FIPS 204 page lists potential updates dated 2026-07-31; an implementation review must reconcile applicable corrections explicitly. A reference to the landing page alone is not evidence that every correction was reviewed.

Allocate nothing speculatively. Witness version, address encoding, descriptor and PSBT fields must be reconciled with existing proposals and their allocation processes. The fixed format must remain explicit about which later changes require a new output version or other consensus analysis.

**Pass criterion:** no unresolved ambiguity that allows two conforming implementations to disagree about parsing, signed bytes or acceptance. Every normative rule has a traceable test obligation. An unresolved work limit remains a deployment blocker.

### 2. Check cryptographic and policy composition

Review the full signature transcript, key-commitment domains, canonical key encoding, complete policy commitment, chosen-policy collisions, targeted substitutions, multi-user effects and signer independence. Assess the combination under the stated quantum adversary; do not transfer a primitive's security category to the entire construction without justification.

The implementation must use the specified pure ML-DSA interface correctly. Internal message processing is public-key dependent. Supplying a precomputed internal value or another API is not interchangeable without a demonstrated equivalence and domain review.

**Pass criterion:** no unresolved attack violating a claimed property; written acceptance or rejection of every residual hash and migration boundary. No claim that a shorter seed gains entropy through expansion.

### 3. Establish agreement between implementations

Use separately implemented parsers and transaction-digest code, together with independently reviewed verification implementations. Two language bindings around the same underlying library do not constitute two independent cryptographic implementations. Record shared components accurately.

Run the applicable official ML-DSA vectors, exact integration vectors, and generated malformed-input corpus against both implementations. Preserve the inputs, expected outputs, generator versions and reproducible commands.

**Pass criterion:** all defined valid and invalid vectors produce the specified result, with **zero acceptance or digest disagreements** between the implementations. Code review, fuzzing and sanitizers supplement these vectors; they do not prove absence of bugs. No such results are currently claimed.

### 4. Measure resource costs before fixing a work budget

Measure key generation, signing, verification and transaction hashing separately. Include successful verification, structurally valid failures, full blocks, repeated mempool admission, cache misses, malformed inputs and maximum-threshold policies. Do not infer a safe CPU limit from large signatures.

Publish hardware model, core count and frequency, RAM, operating system, compiler flags, library commits, sample counts, latency distributions and peak memory. Include an ordinary full-node machine, an ARM full-node environment and the actual constrained signing hardware being claimed as supported. Name untested environments.

Derive a proposed block-work cap from a documented full-block validation-time budget and conservative adversarial measurements. State how attempts are charged, how transaction-level hashes are cached and why the cap composes with other input types. Consensus outcomes must not depend on wall-clock time or benchmark results at runtime.

**Pass criterion:** the proposed numeric limits and relay rules satisfy the agreed resource budget on the declared support baseline, including worst-case constructed blocks. If that evidence is absent, leave the numeric limit unresolved and do not recommend activation.

### 5. Demonstrate recovery and signing-device behavior

Specify key derivation, seed entropy, complete policy backup, receiving-key discovery, change recognition and transport before claiming wallet compatibility. In the commitment policy, the backup must retain all `n` public-key commitments; the two remaining participants in a 2-of-3 wallet must not need the lost participant's full public key or secret merely to reconstruct the policy.

Test restoration after unbroadcast signatures, aborted operations, replacement transactions, stale backups, lost devices and concurrent restored instances. Test wrong metadata and a malicious coordinator. Audit signing randomness, secret erasure, firmware authentication, device display, timing leakage and fault countermeasures on the actual hardware.

**Pass criterion:** every specified recovery scenario produces the same intended policy and authorization, or an explicit documented failure when required material is missing. No per-signature one-time-slot record is needed. No silent downgrade is permitted. Hardware claims name exact tested models and firmware.

### 6. Assess fees, relay and network capacity

Reproduce costs including public keys, commitments, signatures, indices, length prefixes and all transaction overhead. Compare 1-of-1, 2-of-3 and maximum-threshold policies, plus consolidation and batching examples. Separate bytes, weight, CPU, memory and fee-rate scenarios.

Check current relay constraints separately from consensus limits. Bitcoin Core currently limits standard transactions to 400,000 weight units; a hypothetical 16-of-16 SLH-DSA-256s alternative can exceed that even though a block permits 4,000,000 weight units. BIP 141 recognizes witness programs of only 2 to 40 bytes, so a 64-byte policy root is not a drop-in substitution for the current 32-byte program.

Model future spending costs and small-output viability. Describe how a wallet reserves fee capacity, avoids uneconomical UTXOs and recognizes safe change. A lower fee multiplier obtained by discounting data is not a reduction in the underlying data or verification work.

**Pass criterion:** an explicit economic and network-resource argument for the selected profile, with reproducible assumptions and no claim of fee neutrality or broad throughput based solely on one transaction. The stateful-selection incentive is removed only inside the fixed candidate format; cheaper legacy or other output types can still exist.

## Prospective adversarial test matrix

These are required future tests, not executed results.

| Area | Representative cases | Expected result |
| --- | --- | --- |
| Dispatch | Wrong witness-program length; P2SH wrapping; nonempty scriptSig; activation-boundary reorg | Apply the specified activated rules and preserve the documented preactivation boundary |
| Policy | `m=0`; `n=0`; `m>n`; `n>16`; wrong length; duplicate/unsorted commitments; unknown version | Reject before expensive verification |
| Witness | Extra/missing items; index not one byte; 2,591/2,593-byte key; 4,626/4,628-byte signature; appended flags/annex | Reject |
| Signer selection | Repeated/nonincreasing index; index at or above `n`; key does not match commitment | Reject |
| Signature decoding | Noncanonical or out-of-range ML-DSA components; invalid hints; wrong suite or key | Reject under the exact verifier |
| Context/API | Wrong context; double context framing; HashML-DSA instead of pure mode; wrong public-key-dependent internal message | Reject, with cross-implementation agreement |
| Transaction binding | Mutate destination, amount, input outpoint, spent amount/script, sequence, counts, version or locktime | Prior signature no longer authorizes the changed committed data |
| Domain binding | Change input index, policy commitment, witness version or configured network domain | Prior signature fails where the specification distinguishes the domain |
| Alternate authorization | ECC-only, stateful signature, script branch or unknown algorithm bytes | No successful fallback |
| Wallet substitution | Weaker threshold, changed cosigner, unregistered receiving policy or disguised weaker change | Signer detects and rejects the substitution |
| Recovery | Lose one participant in 2-of-3; restore stale backup; sign on two restored instances; missing commitment record | Correct recovery when sufficient authentic material exists; explicit failure otherwise |
| Resource stress | Maximum policies, full valid/invalid blocks, repeated submissions, cache misses, parser overflows | Deterministic bounded processing under the calibrated rules |

The matrix must expand when an implementation reveals additional edge cases. A test name or checklist mark is not evidence without a reproducible result tied to a commit.

## Stop or redesign conditions

- An existing proposal can meet the same requirements with less consensus complexity and comparable or better recovery and cost.
- A counterexample invalidates the claimed transaction or policy binding, or the residual commitment strength is unacceptable for the chosen threat model.
- Safe signing and verification cannot fit the agreed hardware or node-resource budgets.
- Recovery requires missing cosigner secrets, historical signing-slot state, or policy information the proposed backup cannot reliably preserve.
- Fees and capacity make the intended use impractical, and the apparent remedy merely hides or transfers resource costs.
- Required operational features would introduce an unreviewed alternate authorization path or substantially broaden the fixed-format scope.
- Independent reviewers cannot reproduce the results or identify what the proposal contributes beyond existing work.

## Publication and review record

This remains an own-fork discussion draft. [BIP 3](https://github.com/bitcoin/bips/blob/master/bip-0003.md) provides the formal process; numbered publication and adoption are separate matters. A specification cannot claim Complete status without the working reference implementation and comprehensive vectors required by that process.

For each substantive review, record the reviewer, exact revision, scope, method, findings, resolution and remaining objections. Separate public human review, implementation testing and AI-assisted document checks. No endorsement by a standards body, Bitcoin developer, wallet vendor or commentator is implied.

## References

- [FIPS 204 and correction notices](https://csrc.nist.gov/pubs/fips/204/final).
- [Bitcoin Core policy constants](https://github.com/bitcoin/bitcoin/blob/master/src/policy/policy.h).
- [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki).
- [BIP 3](https://github.com/bitcoin/bips/blob/master/bip-0003.md).
