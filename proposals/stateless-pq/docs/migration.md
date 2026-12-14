<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Migration and long-term security

Research revision 0.2.0 — 2026-12-14.

This document accompanies the [candidate specification](../bip-stateless-pq-authorization.md). Its protection begins with an output committed to the new, activated authorization rule. Installing software does not change an existing UTXO's spending conditions. The proposed format does not disable legacy spending, set a quantum-computer deadline, or guarantee recovery after an attacker can satisfy the old conditions.

“Post-quantum” here means designed to resist currently known quantum attacks under stated assumptions. It is not a promise that ML-DSA, its implementation, or Bitcoin's remaining components can never fail.

## 1. Inventory the actual exposure

An inventory must examine each spendable path and disclosures outside the blockchain. A quantum attacker able to recover an elliptic-curve private key from its public key presents two different problems: long exposure while funds remain unspent, and short exposure while an ordinary spending transaction awaits confirmation. BIP 341 discusses the latter limitation of public-key hashes; [BIP 360](https://github.com/bitcoin/bips/blob/59520473c15be207f36155a0c83f0351de260436/bip-0360.mediawiki) explicitly distinguishes the two threat windows.

| Existing output or information | Long exposure | Exposure when spending | Migration implication |
| --- | --- | --- | --- |
| P2PK or bare elliptic-curve multisig | Public keys appear in the output script. | Already exposed. | Prioritize while old authorization remains secure; adding more ECC signers does not remove the common algorithmic weakness. |
| P2TR | The output contains an elliptic-curve public key. | Key-path or script-path spending does not undo earlier exposure. | A PQ script branch alone is insufficient because the independent key path remains. Even a deliberately unknown internal private key does not remove the public output key as a quantum discrete-log target. |
| Fresh P2PKH or P2WPKH | The public key is hidden by its hash only if it has not been revealed elsewhere. | The normal spend reveals the public key. | A sufficiently fast attacker can race the transfer during confirmation. “Unused address” is not a complete exposure test. |
| Reused P2PKH or P2WPKH | A previous use of the same key can expose it for other unspent outputs. | Further exposure may add little. | Group by underlying keys and disclosures, not only by address or current UTXO age. |
| P2SH or P2WSH | Depends on whether the redeem/witness script and its keys have been disclosed. | The spend reveals the script needed for that path. | Inspect the entire policy and off-chain copies; a script hash does not upgrade an ECC signature. |
| P2MR with ECC-only authorization | There is no exposed ECC output key, but leaf keys may be disclosed through other use or policy sharing. | Spending an ECC leaf reveals its key. | The proposed container helps long-exposure risk; PQ signatures are still needed for short-exposure resistance. |
| Mixed, wrapped, or unfamiliar policies | Depends on every satisfiable path and external disclosure. | Depends on the selected path. | One PQ branch does not establish PQ protection if another path authorizes independently with ECC. |

The witness and Taproot behavior above follows [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki) and [BIP 341](https://github.com/bitcoin/bips/blob/master/bip-0341.mediawiki). The quantum consequences are an analysis of those authorization rules, not a claim that an attack is currently available.

These categories describe ECC-key exposure, not a complete security rating. Hiding a key or script also relies on the relevant hash commitment: the 20-byte HASH160 commitment in P2WPKH and the 32-byte SHA-256 commitment in P2WSH have different margins. A previously unused hashed address must not be labeled fully PQ secure merely because its public key is absent from the chain.

A blockchain scan cannot see every exposure: abandoned or unconfirmed transactions, stale blocks, signing requests, fork-chain transactions, descriptor sharing, watch-only services, cosigner exchanges, and exported account public keys can matter. The proposed [BIP 362 quantum-vulnerable-output taxonomy](https://github.com/duncan0k/bips/blob/89b9ef8ea23564372654097ddc5e0618172a7a8d/bip-0362.md) is relevant inventory work, not a guarantee that hidden information can be measured from chain data.

## 2. Treat exposed extended public keys seriously

[BIP 32](https://github.com/bitcoin/bips/blob/master/bip-0032.mediawiki) defines an extended public key as a public point and chain code. If an attacker recovers the corresponding private scalar, those two values form the extended private key at that node. **Our inference from BIP 32:** the attacker can then derive both normal and hardened descendants below that node. A hardened ancestor above it remains a different secret; compromise of an account xpub does not by itself prove recovery of the original wallet seed.

Consequently, deriving a PQ participant's only secret from an old ECC account private key can preserve the very vulnerability being removed. Use independently generated PQ participant roots with the required entropy. Reuse of an original seed needs a separate assessment of its entropy, derivation and disclosure history; longer derived bytes do not increase the seed's entropy. See [recovery requirements](recovery.md).

## 3. A migration sequence without an invented deadline

| Phase | Required action and limit |
| --- | --- |
| Before deployment | Complete consensus, cryptographic, wallet, resource, recovery and interoperability review. Allocate and activate the output type through the actual Bitcoin process. Proposed witness addresses must not be treated as protected before activation. |
| While legacy authorization remains secure | Inventory exposure, establish fresh PQ participant material, authenticate the complete policy, verify recovery, and create a valid legacy spend to the new output. Prioritization depends on exposure, value, operational readiness and costs. |
| While the transfer is unconfirmed | The input is still controlled by its legacy conditions. A replacement or conflicting transaction may be possible. A PQ destination does not protect an input that has not been spent into it. |
| After confirmation | Protection of the new output depends on chain security and reorganization risk as well as the new authorization. Subsequent change and custody transfers must preserve the intended policy. |
| Before a future weakness becomes exploitable | A different algorithm or policy requires an authorized transfer to a separately supported output. Do this while the existing quorum and authorization remain secure. |

This document selects no arbitrary sunset height, migration period, or universal confirmation count. It neither requires owners to freeze legacy coins nor assumes that a late emergency upgrade can reverse key compromise. [BIP 361](https://github.com/bitcoin/bips/blob/da7cc678d522c7ff09d3d4e3b5de1a1ccc1e90c9/bip-0361.mediawiki) is separate draft migration and sunset work; its proposed restrictions are not inherited by this candidate.

Private submission to miners or other reduced-exposure routing may shorten the public attack window. It is not a cryptographic guarantee: the recipient of the transaction sees the old credential, inclusion is uncertain, and a reorganization can reopen the window. A credible migration plan must work before key recovery is fast enough to defeat the transfer, rather than depend on a favorable last-minute race.

## 4. What legacy rescue can and cannot prove

Once owner and attacker possess credentials that satisfy the same old spending rule, a valid old signature alone cannot identify the historical owner. A new PQ key named in a transaction does not resolve this ambiguity: either party can name one.

Additional surviving evidence may exist in some wallets, including an independently secret seed, an ancestor secret, a minikey, or a commitment established before compromise. Research on [ownership recovery after an ECC break](https://delvingbitcoin.org/t/what-survives-an-elliptic-curve-break-ownership-recovery-and-migration-of-existing-coins/3637) and [commit-reveal migration](https://delvingbitcoin.org/t/commit-reveal-for-pq-migration/2419) explores such distinctions. These are conditional design directions, not universal rescue mechanisms.

A concrete rescue proposal would have to define the evidence, establish that it survives the relevant compromise, supply a suitable PQ-secure proof system, bind the proof to the full intended transfer, bound validation resources, and specify a consensus-compatible proof carrier for each supported legacy output. Existing witness types have exact validation rules: appending extra data to a P2WPKH witness is not automatically a valid soft fork. No such mechanism is specified or implemented here. An exposed random ECC key with no independent earlier evidence has no generic owner-identification rescue supplied by this proposal.

## 5. Fees, small outputs and change

The fixed format removes a cheaper stateful signing choice **inside this format**. It does not remove users' ability to choose cheaper legacy outputs elsewhere in Bitcoin. Claiming that it eliminates all fee incentives toward weaker authorization would therefore be incorrect.

The [cost analysis](costs.md) must include the complete policy, selected public keys, signatures, inputs and outputs. Ordinary witness weight still applies; large signature bytes consume propagation, storage and validation resources even if an accounting rule discounts them. A proposed fee discount cannot be described as eliminating those costs.

Wallets need a dust and economic-spend policy based on the new output's actual future spend size and expected feerate, not an inherited P2TR estimate. Dust policy and economic viability are different from consensus validity. Consolidating small legacy outputs before migration can reduce later input costs, but links ownership and changes exposure; it is a wallet decision, not a consensus requirement. No specific economic threshold is justified without the applicable relay policy and fee assumptions.

Change must return to an authenticated protected policy. Sending change to an ECC-only address reintroduces the risk for that amount. A payment to a recipient who chooses a legacy address remains possible under the transaction rules, but the resulting output has that recipient's chosen protection. Wallets must not label all resulting outputs PQ protected merely because one input was.

## 6. Inheritance, participant loss and rekeying

Fixed m-of-n authorization supplies no timelocked inheritance or emergency recovery branch. Heirs or replacement operators need the intended signing quorum and authentic policy and derivation records. Recovery must remain possible when up to n-m participants are unavailable; this is why all n public-key commitments must be backed up even though only m secrets are required.

Replacing a participant, threshold, or root secret requires spending the old output into a new policy. It cannot be achieved by editing a descriptor or substituting a new key during recovery. Loss of too many secrets or required policy records can make funds unspendable. A timelocked recovery design, if wanted, requires a separately analyzed authorization format rather than a hidden fallback added to this one.

## 7. Future algorithms and whole-system limits

The candidate rejects unknown policy versions and supplies one signature suite. Later making an otherwise rejected policy valid expands the accepted spend set; that is not automatically a soft fork. The honest upgrade path is separately activated output support followed by an authorized transfer. Tightening old rules may be soft-fork-compatible, but can strand outputs and is not a substitute for migration planning.

The candidate uses 64-byte key commitments and transaction component hashes, and a 64-byte application signing message. Its output program remains a 32-byte SHA-256 policy commitment. [BIP 141](https://github.com/bitcoin/bips/blob/master/bip-0141.mediawiki) permits witness programs of 2–40 bytes, so a 64-byte output program is not a drop-in change to that envelope.

A fixed funded commitment's targeted preimage or second-preimage resistance must be distinguished from resistance to an attacker constructing any colliding pair. Neither “all coins are limited to 128-bit targeted theft resistance” nor “everything is Category 5 now” follows from the program length. Transaction identifiers, witness transaction identifiers, block commitments, proof of work, software and network assumptions remain outside the signature replacement. The [threat model](threat-model.md) must assess these separately. Long-term security therefore requires reviewed primitives, operational recovery, continued monitoring and a practical transfer path; a larger parameter number alone supplies none of those guarantees.
