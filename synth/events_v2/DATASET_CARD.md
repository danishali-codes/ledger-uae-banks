# Dataset card: Ledger SMS events v2.0.0

## Intended use

Supervised development of SMS event detection, status/direction classification, evidence-grounded field extraction, event grouping and abstention behavior. Intended deployment targets are offline Android and browser applications. This dataset is a synthetic starting point and regression suite, not evidence of real-world accuracy or a comprehensive bank-format registry.

## Contents and coverage

24,000 messages: 16,000 train, 4,000 validation, 4,000 synthetic challenge. The release contains 22 event types and a message-level multi-event wrapper, with English, Arabic and mixed-prefix variants. Standing-order notices are scheduled transfers. Exact counts are in `release/manifest.json`.

There are **192 authored format families**: 24 scenarios (including transfer directions and scheduled orders), four styles each in English and Arabic. Mixed-language examples prepend an Arabic notification to an English format and share that English family ID; they are not counted as independent formats. Mixed examples do not provide broad natural code-switching coverage. Arabic phrasing has not had an independent native-speaker audit.

The language label describes the format scenario, not an independently annotated language-ID task. For example, an English sentence can contain an Arabic currency abbreviation.

Style indices 0/1 are training, 2 validation, 3 challenge for each scenario/language. English and Arabic translations of each style index stay in the same partition. Merchant identities are also partitioned using a stable hash before descriptor variants are made. No family or visible public merchant identity crosses the three splits. This deliberately tests both format and merchant novelty, not just random new amounts in familiar templates.

Each record includes exact event ranges, entity spans, normalized values, missing fields, review policy targets, source metadata, scenario/version and seed. Offsets are both Unicode-code-point and UTF-16-unit based. BIO exports use deterministic text-only tokenization; gold boundaries do not influence tokenization. Adjacent amount/currency and Arabic-Indic digits are supported. The supplied tests reject incorrect numeric normalization and unsupported populated fields.

Field roles distinguish transaction amounts, balances, fees, original-currency amounts, requested/advertised amounts and amounts due. Dates without a trustworthy interpretation are null in the adversarial fixtures. The generator uses ISO dates or unambiguous day-first dates, and it preserves minute precision for displayed times. No timezone is invented into extracted transaction fields.

## Construction and provenance

All SMS wording is independently authored and illustrative. No actual bank sender IDs or authenticated bank wording are claimed. Sender metadata says `SYNTHETIC-SCENARIO`, not a randomly assigned real bank. Country/currency scenarios are synthetic and do not establish real coverage of a bank or geography.

The generator reads only the existing **public** `synth/gazetteer/merchants.csv`. Training-eligible entries use structured Wikidata facts under CC0 or project-authored/owned public business-name facts. Each visible merchant has source/license metadata. Private SMS, mined private templates, user corrections and private trained weights are never read. Counterparties are explicitly fictional `SYNTHETIC BENEFICIARY ...` values; other fictional businesses are marked as such. Card suffixes, account suffixes, OTPs, references, dates and amounts are randomly generated, not copied from real records.

The structured-fact license source is [Wikidata licensing](https://www.wikidata.org/wiki/Wikidata:Licensing), accessed in the earlier public research on 8 November 2026. The public gazetteer hash is included in the manifest, and its full per-entry provenance remains in the gazetteer/research register. No bank webpage, forum message, screenshot or unknown-license SMS corpus is copied into the v2 training data.

Engineering documentation consulted on 29 November 2026: [ONNX Runtime Web](https://onnxruntime.ai/docs/get-started/with-javascript/web.html), [ONNX Runtime mobile](https://onnxruntime.ai/docs/tutorials/mobile/), and [Google Play SMS permissions](https://support.google.com/googleplay/android-developer/answer/10208820). These are reference-only, not training text sources.

## Perturbations and unknown cases

The generator varies descriptor casing/branch suffixes, decimal grouping, Arabic-Indic digits, currencies (including three-decimal GCC currencies), whitespace/newlines/NBSP, non-BMP emoji, missing required fields, boundary-safe truncation, multiple money roles and multi-event messages. After truncation, deleted fields become null; complete hidden values are not retained as extraction targets. If explicit status evidence is truncated, the financial status becomes unknown and the policy requires review.

Static non-financial notices sometimes repeat their wording. To avoid exact duplicate text records, repeated instances receive an explicitly synthetic `msgid` suffix. Such suffixes add **no semantic format diversity** and may create an artificial feature; do not confuse unique row counts with unique formats. The corpus is roughly balanced for development, not a measurement of real inbox frequencies.

FX values are illustrative engineering scenarios, not historical rates. Amount ranges are broad random stress tests, not public-price estimates or empirical household distributions. Some annotated numeric roles may occur only rarely; inspect counts before claiming sufficient coverage. Public business identity/category mappings are not verified statement descriptors. Fictional, missing or ambiguous merchant categories stay unresolved. This release does not solve the 12-class spending categorizer by itself.

The hand-authored edge-case suite covers OTP vs debit, requested personal transfers, ambiguous debits, repeated transaction/balance numbers, declined activity, ambiguous dates, Arabic digits, three-decimal currency, unsupported language and partial amounts. It is a regression suite, not a statistically representative test set.

## What the labels mean

Event and field labels are generator-authored targets. `ledger_action` is a conservative example policy, not a trained confidence score. `record` still requires independently calibrated production confidence and reconciliation checks. Cash movement is not automatically categorized spending; a card repayment is held for account reconciliation. No sensitive field needs to be persisted merely because it was annotated synthetically—production code can identify and then discard OTP values.

Both populated and missing values need evaluation. A model that returns null everywhere must not receive a high extraction score just because many fields are absent. A model that gets event type right but substitutes balance for amount must fail whole-record evaluation. Review/abstention coverage and the precision of automatically accepted records must be reported together.

## Licensing and limitations

See `LICENSE-DATA.md`: the new text/annotations are project-authored for the owner's training/evaluation, with reused Wikidata facts already CC0. No additional public-distribution license is selected on the owner's behalf. Business names/trademarks remain their owners' marks; no affiliation or real transaction is implied. This provenance statement does not change the status of private inputs or unknown-license external datasets elsewhere in the project.

The authoring/normalization checks can detect structural errors but cannot establish that every sentence is natural, that every semantic annotation is ideal, or that a model will recognize unfamiliar real messages. Broad multilingual support, adversarial spam/phishing, OCR errors, arbitrary currency/date formats, international banking conventions and complex reconciliation require further data and evaluation.

The required next validation is an independently reviewed local real-message benchmark following `ANNOTATION_GUIDE.md`. Its texts and labels must remain outside the public source/release directories. Do not use the old merchant-category benchmark as if it were event/NER gold.
