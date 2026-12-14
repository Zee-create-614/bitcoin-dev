<!-- SPDX-License-Identifier: BSD-2-Clause -->

# Evidence and revision record

Version 0.2.0 · 2026-12-14

## Results actually obtained

| Item | Method | Result and limit |
| --- | --- | --- |
| Current standards and proposals | Read NIST FIPS204/205, current draft notices, Bitcoin BIPs and authors' proposals | Informs design choices; does not certify integration |
| Candidate serialization sizes | Execute analysis/cost_model.py using synthetic data | Sixteen CSV rows generated; six known witness/weight/vsize fixtures agree |
| Serialization boundaries | Execute CompactSize vectors and invalid-policy cases | Stated cases pass; this is a size serializer, not a consensus parser |
| Independent arithmetic method | Separate AI-assisted recalculation of all rows | Sizes, framing, rounding, fees and ratios agree |
| Candidate document review | Parallel AI-assisted cryptography, migration and adversarial reviews | Specific design changes incorporated; no independent human audit |
| Local links and version consistency | Repository document checks | Referenced local documents present at publication |

The comparison figures are derived from exact public key and signature sizes and the documented synthetic transaction model. They are not presented as measured verification speed, hardware support or executed post-quantum signatures.

## Results not obtained

No candidate cryptographic implementation, Bitcoin Core patch, valid signed transaction vector, interoperable wallet, physical signing-device test, fuzz campaign against an implemented verifier, calibrated work limit, independent human audit or network activation result exists. A readable specification and passing arithmetic are insufficient evidence for using real funds.

## Why this revision differs

The first candidate selected a compact standardized hash-based suite without sufficiently establishing its superiority or addressing migration. The revision records a comparative suite decision, treats ML-DSA-87 as the main candidate, accounts for large public keys in multisig, introduces explicitly reviewed 64-byte key identifiers and transaction hashes, and adds a migration/recovery assessment.

The new output still has a 32-byte policy commitment. The evidence record does not turn Category5 primitive parameters into a claim about every system property. No independent security proof for the complete construction is asserted.

## Source and reproducibility limits

Sources are linked beside the claims they support in the individual documents. GitHub proposals and research threads can change; the [related-work record](related-work.md) identifies relevant version differences and pinned revisions where available. Standards are identified by publication and table/section. The FIPS204 landing page lists a potential-updates spreadsheet; its contents could not be retrieved in this review, and resolving the current correction baseline is an explicit implementation gate.

All design review described here was AI assisted. Source authors did not review or endorse this proposal merely because their work is cited. An external review record must identify a human reviewer, exact commit, method, findings and resolution before it is represented as such.

The v0.1 publication is preserved at [commit43a130d](https://github.com/Zee-create-614/bitcoin-dev/tree/43a130dcd481449b134f4cc35e97e03aaa3ac1ab/proposals/stateless-pq). This v0.2 revision is an unnumbered research draft, not a formal upstream BIP submission.
