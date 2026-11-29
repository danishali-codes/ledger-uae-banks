# Release verification — v2.0.0

Generated 24,000 examples with seed 20261129; 16,000 train, 4,000 validation and 4,000 synthetic challenge. This is a separate task/release; the previous private-data benchmark and its frozen test were not changed.

- All 24,000 full records passed evidence, normalization, event-scope and code-point/UTF-16 span checks: 94,194 annotated entities.
- All BIO files matched deterministic text-only tokenization, with zero ignored/cross-boundary tokens.
- All 22 event types were present; 568 generated messages contained multiple events.
- Format groups were disjoint: 96 train / 48 validation / 48 challenge families. Visible public merchant identities were disjoint: 732 / 219 / 134.
- All release file hashes matched the manifest, and CSV IDs/text matched the authoritative JSONL.
- All 13 hand-authored adversarial fixtures passed both procedural checks and the JSON Schema contract.
- Nine regression tests passed, including hallucination penalties, false-booked OTPs, correct numeric normalization, Unicode offsets, missing targets and byte-reproducible gzip exports.
- The coarse character-feature type baseline scored synthetic validation macro-F1 0.5288 and challenge macro-F1 0.6820. It uses text only. It is not an entity extractor, deployed model, calibrated confidence gate, or real-data accuracy claim.
- Generation/audit use only project-authored patterns and the approved public gazetteer. No private input or private-derived template was opened for this release. New external references are cited as engineering documentation, not copied training text.

Synthetic schema validity is not semantic proof or real-world reliability. Native Arabic review, an independent real event/span benchmark, training an extractor and Android/browser model parity remain next milestones.
