# Ledger: reliable SMS understanding on Android and in the browser

Design version 2.0.0 — 29 November 2026. Target: offline Android and browser implementations with a shared contract, regression corpus and model artifacts. This is a system design and training-data foundation; it is not a production-ready universal parser or a claim of 99% accuracy.

## Product contract

The system should handle arbitrary incoming text without crashing or forcing it into a financial category. It should explain the evidence for extracted fields and abstain when the evidence is missing or conflicting. Accuracy and automatic-processing coverage must be measured together.

Separate three questions:

1. What happened? Identify one or more events, their direction and status.
2. What does the message actually say? Extract supported fields, with text locations.
3. Is it a settled expense, and what spending category is justified? Classify spending only after event interpretation. A transfer recipient is a counterparty, not necessarily a merchant.

An OTP about a proposed purchase is an authentication event. A payment-due notice is not a debit. A declined or pending purchase should not enter settled spending. A refund and a purchase in one SMS are separate events. A debit with no explanation remains an unknown debit requiring review.

## Processing stages

| Stage | Input/output | Failure behavior |
|---|---|---|
| Import and deduplication | Original SMS text, sender hint, receipt timestamp, local account context → immutable message ID | Keep duplicates linked; do not delete evidence or book the same alert twice |
| Text handling | Preserve original; build Unicode/normalization offset maps | Never return offsets into a different string; flag decoding/unsupported scripts |
| Known-format parser | Locally trusted, versioned template + slot extraction | A partial match is not success. Reject changed clauses, conflicting numbers and unsupported status |
| General model fallback | Text → event boundaries/types/direction/status + entity spans | Unknown/ambiguous is a valid result. Keep per-field uncertainty |
| Role assignment and normalization | Spans → amount vs balance vs fee; original vs settled currency; dates and counterparties | Missing becomes null. Ambiguous numeric dates stay unresolved without trustworthy locale |
| Validation and confidence gate | Candidate records + evidence + calibrated scores → accept/review/ignore | Failed checks or unsupported formats trigger review; a syntactically valid number is not proof it is the right number |
| Spending categorizer | Settled purchase/bill + merchant evidence → category suggestion | Ambiguous aggregators can remain uncategorized while the transaction is retained |
| Reconciliation and storage | Accepted event → account-aware ledger movement | Link transfer pairs, reversals, refunds and authorizations; keep manual corrections reversible |

Sender text is an input hint, not authenticated proof of a bank. Text classification cannot establish that an SMS itself is genuine. No remote model call is required in the normal processing path.

## Shared event contract

`schema.json` and `schema.py` define the synthetic training contract. Each message has `events[]`, `event_ranges[]`, and `entities[]`. Production predictions should keep the same semantic fields and add confidence, model/parser version and review reasons; they must not copy gold labels or generator metadata into model inputs.

Event types: purchase, transfer, cash withdrawal/deposit, salary, bill payment, refund, reversal, fee, interest, card payment, OTP, offer, statement, payment due, balance, security alert, account notice, delivery, appointment, personal and unknown. Standing orders are transfers with `scheduled` status. `multi_event` is a message-level wrapper, not a financial event.

Direction and status are separate labels. Supported statuses include posted, pending, declined, reversed, scheduled, requested, not applicable and unknown. Unknown is not the same as non-financial. Do not invent an account direction when a card-payment notice lacks account context.

Every populated field has one or more evidence spans and a normalized value. Money uses decimal strings, not binary floats. Original purchase amount, settled amount, fee, balance, requested amount and amount due are different roles. In this release `transaction_amount/currency` is the displayed settled/posted amount; `original_amount/currency` and `fx_rate` are separate where stated. Do not calculate missing settlement information from approximate FX rates.

Transaction date and time are separate from the receipt timestamp. Minute precision remains minute precision. No timezone is inferred into extracted fields. An application can use the receipt time as a clearly labelled fallback for ordering, never as a fabricated transaction timestamp.

Offsets are end-exclusive. `start/end` count Unicode code points; `start_utf16/end_utf16` count UTF-16 code units for JavaScript and Kotlin string slicing. Emoji outside the BMP occupy two UTF-16 units. All offsets refer to the exact unmodified `text` field. Android/browser golden fixtures must return identical substrings and normalized values.

## Models to compare

Begin with the supplied character-feature logistic baseline to expose dataset weaknesses. It tests only coarse message type. It is not a field extractor and its synthetic scores are not real-world accuracy.

For deployment, compare a small character encoder and a small multilingual encoder on the same real benchmark before selecting one. A shared encoder can feed event-type/direction/status heads and a span tagger; an event-boundary/grouping component is necessary for multi-event messages. Do not simply attach every amount in a long SMS to its first event.

Character models avoid relying on whitespace segmentation for Arabic, missing spaces and descriptors. They still require explicit treatment of unknown scripts and long texts. A multilingual teacher can label/paraphrase licensed synthetic data offline, but its proposed annotations must pass the same evidence checks and independent review. Teacher output is not automatically gold.

Use the original 12-class Ledger categorizer as a separate downstream baseline. There is no evidence yet that replacing all stages with one larger model will be better.

## Android and browser implementation

Use a versioned ONNX model bundle as the initial portability target, with the same label IDs, vocabulary, tokenizer/offset logic, limits and normalization rules. Start with native Android CPU inference and browser WebAssembly CPU inference; acceleration is optional after measured parity. The ONNX Runtime [mobile guide](https://onnxruntime.ai/docs/tutorials/mobile/) and [web guide](https://onnxruntime.ai/docs/get-started/with-javascript/web.html) describe the available runtimes. This is a deployment target, not a claim that a trained compatible bundle is delivered here.

Model size, runtime size, load time, peak memory, warm/cold latency and battery use must be measured separately. Quantization requires checking field accuracy and confidence calibration again. Do not assume MobileBERT/TinyBERT automatically fits a 5–20 MB total app budget.

Browser: file upload/paste first; parsing in a Web Worker; model assets cached for offline use. Browser code cannot be assumed to read the phone's SMS inbox. Do not send uploaded text to analytics or error-reporting services.

Android: implement import/share-to-app first so the same pipeline is testable without depending on inbox access. Native SMS access is a separate platform integration. Google Play lists an SMS-based money-management exception subject to review; permission eligibility is not automatic. See the [official SMS permissions policy](https://support.google.com/googleplay/android-developer/answer/10208820). A user denying access must still be able to import messages manually.

Long texts must not silently lose later events at the model's input limit. Until overlapping-window extraction and event reconciliation are tested, return review for overflow instead of accepting a first-window-only prediction.

## Confidence and correction behavior

Calibrate on real, held-out validation messages. A model's largest softmax score is not a guarantee, especially for unfamiliar senders, scripts and formats. Use separate checks for event/status correctness and crucial field correctness, plus a joint record-level acceptance score. A balance check is soft evidence because missing messages, credit limits, fees and FX can break arithmetic.

Choose a desired accepted-record precision and report the achievable coverage with uncertainty bounds. For example, “target at least 99.5% correct accepted financial records” is a product objective to validate, not an achieved claim. Report false-booked OTPs/promotions/declines separately. Do not compensate for unacceptable false financial entries with high accuracy on easy notices.

A correction is local to a specific account/format context. Save a narrowly scoped, versioned parser rule or correction record; test it against the local regression suite before activation. An unfamiliar format change must still trigger review. One confirmation does not prove that every future alert from that bank is safe.

Store user-specific corrections and account/merchant mappings separately from public model weights. Export or delete them independently. The new public generator reads no private SMS or private-derived template; private examples are not needed to regenerate this release.

## Training and evaluation sequence

1. Freeze the ontology and annotation guide; adjudicate a representative local real-message sample, including genuine negatives and unknown cases. Keep it outside synced/source folders. Existing merchant-category labels are not event/span gold labels.
2. Use synthetic train data for event/span learning. Real data can remain evaluation-only if that is the privacy requirement. No customer text goes to a hosted teacher.
3. Tune on a separate real validation set. Hold out whole bank/template/person/time groups where feasible. Deduplicate before splitting; do not create paraphrases of held-out real test messages.
4. Open the untouched real test set after choices are fixed. Measure per-class type F1, exact amount/currency and date normalization, span F1, whole-record exact match, hallucinated fields, accepted-record precision and coverage. Include multi-event and unsupported-language slices.
5. Quantize/export only a model that beats the baseline; run the same golden fixtures through Python, Android and browser. Recalibrate if deployment changes its outputs.

`evaluate.py` scores aggregate results without printing raw messages or values. It separates present-field accuracy from correctly missing fields so predicting null everywhere cannot masquerade as good extraction. It penalizes extra populated fields. Report confidence intervals and slice results in addition to its point estimates.

## What is delivered, and what remains

Delivered: event ontology and contracts, original English/Arabic format families, reproducible 24,000-row synthetic corpus, exact event/entity spans, normalized fields, BIO exports, isolated format/merchant splits, adversarial fixtures, validators, regression tests, a coarse synthetic-only baseline and an evaluator.

Not delivered or claimed: authenticated coverage of all banks, broad natural Arabic/mixed-language coverage, a trained mobile field-extraction model, real-event/NER accuracy, calibrated automatic acceptance, an installed Android app or a browser SMS inbox integration. The next implementation milestone is a reviewed real event/span benchmark and a learned extractor—not blindly multiplying the synthetic row count.
