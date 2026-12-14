<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Threat model

## Protected operation

Authorization of a spend from a future activated output of the candidate format. The owner has correctly generated keys, the required threshold of honest signers, and authentic policy metadata. The proposal is evaluated against a network attacker who sees public transactions and signatures and may control a wallet coordinator or supply malformed inputs.

The relevant property is conditional unforgeability of the required transaction authorizations. No claim of unconditional or permanent quantum immunity is made.

## Security boundaries

| Boundary | Candidate rule | Remaining assumption |
| --- | --- | --- |
| Stateful signing-slot reuse | Only the selected stateless FIPS suite is accepted | Correct implementation of that suite |
| Classical-only bypass | Fixed policy has no ECC key path or alternate branch | Correct activated witness dispatch |
| Hidden script escape | No script tree or interpreter exists in this format | Correct canonical parser |
| Duplicate signer counted twice | Distinct sorted keys and strictly increasing indices | Operational independence of key holders |
| Changed destination, fee, or input data | All-only digest binds required transaction data | Honest signer review and digest implementation |
| Policy substitution | Tagged policy commitment binds threshold and full key list | Authentic policy registration and hash security |
| Resource exhaustion | Bounded witness, threshold and key count | Further block-work budget and adversarial benchmarks required |

## Attacker capabilities to evaluate

An attacker may observe every published or shared signature; ask a coordinator to propose repeated signatures; interrupt a signing flow; provide stale wallet metadata; reorder or duplicate witness items; mutate any transaction field; offer a conflicting transaction; or select malformed signatures intended to maximize validation work.

The stateless suite avoids the particular need to remember which signing slot was consumed. It does not give the coordinator permission to authorize a spend, validate the coordinator's claims, or remove normal double-spend constraints.

## Cryptographic assumptions

The construction relies on the selected SLH-DSA suite and on the hash functions used by the policy and transaction commitments. A complete security analysis must consider the combined construction, multi-user effects, application digest binding, the standard's signing budget, and adversarial key choices. No such original proof is included in this repository.

Using a standardized primitive is not certification of the surrounding system. [FIPS 205](https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.205.pdf) itself distinguishes algorithm conformance from implementation and system security.

The candidate does not require an additional classical signature. That avoids a classical-only bypass but also provides no classical hedge if the chosen PQ implementation or primitive fails. A future hybrid must require all intended components together; an OR alternative would change the security objective.

## Malleability, replay, and fault tolerance

Authorization is bound to the specified transaction digest. Witness byte uniqueness is not promised. Changes to a witness may affect wtxid without changing the base transaction identifier; protocols must not assume stronger signature properties without analysis.

The genesis digest supplies one domain input. Chains sharing that genesis and compatible transaction histories may remain susceptible to replay; this is not a universal fork replay-protection proposal. Separate application contexts or network genesis values do not compensate for wrong signing data.

Multisig can tolerate some independent signing-key failures. It does not diversify the common signature suite, hash function, wallet software, or coordinated supply-chain compromise.

## Explicit exclusions

- Legacy UTXO rescue, freezing, compulsory migration, and claims about inaccessible historical coins.
- Protection from malware extracting enough signing secrets.
- Secure display, human authorization, firmware authenticity, side-channel resistance, or hardware fault immunity supplied by the signature algorithm itself.
- Recovery without the required secrets and public policy records.
- Preservation of existing xpub workflows, compact MuSig-style signing, or current hardware support.
- Network adoption, sufficient fee-market capacity, or predictable fees.
- Proof that the candidate is preferable to a restricted profile of another proposal.

## Deployment boundary

The intended format has no allocated witness version or activation. A symbol in a document does not create protected Bitcoin funds. Existing unknown witness programs can be spent without these proposed checks under current consensus. Any experimental work must therefore remain isolated and must not use real funds.

## Review status

The initial text received AI-assisted structural review and arithmetic cross-checking. It has not received an independent human cryptographic audit, implementation review, or executed adversarial test campaign. All future test expectations are explicitly prospective.
