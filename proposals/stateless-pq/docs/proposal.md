<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Proposal and rationale

Version 0.1.0 · 2026-12-13 · Unnumbered discussion draft

## The problem we are trying to solve

A long-term self-custody design should remain understandable when the original signing device is gone. Its owner may possess an old seed backup, a multisig policy, replacement devices, and an incomplete record of transactions that were attempted. Reconstructing a hidden history of consumed signing slots should not become an additional condition for safe authorization.

Stateful signatures can offer substantial size benefits, but they impose that condition. NIST and the IETF describe the operational constraints of such schemes [1,2]. SHRINCS includes both stateful and stateless signing, and its own state-management guidance documents the risks [3]. This proposal accepts those contributions rather than treating stateless signing as a new discovery.

The narrower question is whether Bitcoin should support a fixed authorization format in which the verifier accepts only a stateless suite, with no cheaper stateful route or independently usable classical route within that format.

## Candidate design

The [BIP-style draft](../bip-stateless-hash-signature-outputs.md) commits to a complete, bounded m-of-n policy using a new, unassigned native witness version. The verifier parses that policy directly and verifies the required distinct SLH-DSA-SHA2-128s signatures. There is no script tree to conceal an alternate route.

This makes a limited claim: an output of this format, if the proposed rules were activated, would require the specified post-quantum authorization. It does not make every Bitcoin output equally secure, prevent users choosing other formats, or establish an unconditional security guarantee.

The signing device still needs secure secret storage, correct transaction display, reliable cryptographic implementation, and authentic wallet metadata. Statelessness removes one category of history-dependent failure, not all wallet failures.

## Why a separate fixed format?

A script-tree construction is more flexible and may be preferable. However, checking one revealed leaf cannot establish what is in every hidden leaf. A wallet can enforce a safe construction policy if it knows the entire tree, but that is a different assurance from a consensus format that contains no alternate branches.

Current Taproot additionally has a key-path spend [4]. Adding a post-quantum script alone does not remove that path. BIP 360 proposes a container without that key path [5], but a container still needs precisely specified post-quantum authorization rules.

The candidate therefore trades script generality for a simple whole-policy condition. The public policy reveals the complete key list and threshold at spend time, which is also a privacy cost. It cannot support arbitrary contracts, script-enforced refund paths, or Lightning's existing spending constructions.

Whether consuming a separate witness version is justified is an open question. A compatible restricted construction within another proposal could be a better outcome than a separate standard.

## Why the standardized hash-based baseline?

The baseline uses an existing NIST suite with unchanged parameters [6]. This supplies a clear reference for review and comparison. It does not make the new transaction digest, wallet integration, or implementation certified.

This choice is intentionally conservative about introducing new signature parameters, and expensive in bytes. The work does not claim hash-based signatures dominate every other family. ML-DSA is a relevant alternative with different assumptions and costs; existing Bitcoin proposals already explore it [7,8]. Choosing a different suite would require fresh analysis, not a marketing claim of stronger cryptography.

## What this does and does not address in the fee debate

Within this candidate output type, a wallet cannot obtain a smaller witness by selecting a stateful signature. That removes the specific incentive to accept a signing-counter burden for a cheaper spend in the same format.

It does **not** lower the cost of stateless signatures. The standardized baseline is larger than stateless SHRINCS. The [cost analysis](costs.md) explicitly calculates the resulting transaction sizes. A proposal that quietly discounted those bytes would merely shift costs toward bandwidth, storage, propagation, or other network resources; this draft introduces no such discount.

This candidate would fail its practical objective if its costs made normal self-custody unusable. Demonstrating simpler recovery is therefore necessary but insufficient. We need measured hardware behavior and an explicit economic assessment before recommending adoption.

## Alternatives reviewers should compare

| Alternative | Question to resolve |
| --- | --- |
| Stateless-only use of existing SHRINCS | Can the same recovery contract be achieved with less integration work and smaller signatures? Which verifier restrictions are needed? |
| Restricted P2MR post-quantum profile | Can wallet policy verification provide adequate assurance without a new fixed output type? |
| ML-DSA authorization | Do its resource benefits and current security assessment justify its different mathematical assumptions? |
| Required PQ-and-classical hybrid | Is the hedge against a PQ implementation defect worth its added complexity? It must not create a classical-only bypass. |
| Stateful signatures with carefully controlled hardware | Are the operational guarantees and ecosystem costs preferable for particular users or institutions? |
| Additional stateless hash research | Can independently reviewed improvements reduce size without reintroducing practical signing-count obligations? |

## What would count as progress?

Progress would be a verified property and its measured price: clear recovery behavior, interoperable implementations, negative tests that reject every prohibited authorization form, bounded adversarial validation cost, and realistic single-key and multisig benchmarks.

The first public draft supplies a candidate to criticize. It does not claim those results already exist. An equally useful result would be evidence that an existing proposal can meet the requirements better, making a separate output type unnecessary.

## References

1. [NIST stateful hash-signature guidance](https://csrc.nist.gov/News/2020/stateful-hash-based-signature-schemes-sp-800-208).
2. [RFC 10033](https://www.rfc-editor.org/rfc/rfc10033.html).
3. [SHRINCS state guide](https://github.com/SHRINCS/shrincs-bip/blob/main/docs/state.md).
4. [BIP 341](https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki).
5. [BIP 360](https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki).
6. [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final).
7. [P2MR ML-DSA-65 draft](https://github.com/bitcoin/bips/pull/2398).
8. [Hybrid ML-DSA-44 draft](https://github.com/bitcoin/bips/pull/2410).
