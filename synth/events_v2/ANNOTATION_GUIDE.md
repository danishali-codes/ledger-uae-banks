# Real-message annotation guide

Keep real texts and labels in external local storage. Do not put them in this release or paste them into hosted labeling prompts. This guide does not authorize collecting anyone else's messages.

## Annotation order

1. Preserve the exact original Unicode text and receipt metadata. Assign a local random ID. Group duplicates before selecting train/validation/test records.
2. Mark each independently described event range. Separate an OTP plus offer, a purchase plus refund, and a transfer plus fee if each describes a separate movement. A fee stated as part of one transfer can also be represented as that transfer's fee field; document the account's convention consistently.
3. Label type, direction and status from the words present. Mark unknown instead of guessing. An OTP is requested authentication, not a posted purchase. A future instruction is scheduled, not posted. Missing bank identity does not invalidate an otherwise clear event type.
4. Mark exact spans, including the entire decimal number but not surrounding currency/labels. Currency gets its own span. Merchant and counterparty are different roles. Keep store numbers inside the merchant descriptor when they are part of the displayed name. Distinguish balance, fee, requested amount and amount due from money actually moved.
5. Normalize what the text supports. Preserve decimal strings, leading zeros in card/OTP identifiers, and currency precision. Do not resolve `03/04/2026` without an explicit trusted date convention. Do not infer a transaction date from SMS receipt metadata.
6. Use null for absent/ambiguous values. Record a review reason for partial amounts, conflicting currencies/statuses, unsupported wording and ambiguous dates. Do not label a fragment with a complete hidden value.
7. Annotate every repeated mention and attach it to the correct event. If two statements genuinely conflict, preserve the conflict rather than inventing a consistent record.
8. Have a second reviewer adjudicate a sample and all disagreements. Record annotation version and provenance locally. A parser's output and synthetic labels are not independent human gold.

## Financial treatment

Posted purchases/bill payments and explicit bank fees can be expenses. Transfers, card repayments and cash movements need account-aware reconciliation; cash withdrawal is not evidence of the eventual spending category. Refunds/reversals link to original entries when possible. Pending/declined activity, notices and promotions do not create settled expenses.

For `AED 500 debited. Ref ...`, amount/currency/direction can be known while event kind and merchant remain unknown. For an OTP authorizing AED 500, use `requested_amount`, not `transaction_amount`. For “minimum spend AED 500,” use `offer_amount`. For a statement, use balance/due roles.

Merchant identity alone may not determine a spending category: marketplaces, app stores, wallets and payment gateways can span categories. Preserve the descriptor and leave the category unresolved when evidence is insufficient.

## Evaluation protocol

Build an evaluation set that includes common and difficult cases, rather than only successfully parsed expenses. Stratify by source, language, message type, status, number of monetary values, missing fields and multiple events. Keep contributors and template groups separated where the data permits. Evaluate a natural-frequency sample as well as a deliberately balanced challenge sample; report their results separately.

Suggested first milestone: a manually reviewed pilot spanning all available event types, followed by a larger frozen set sized to estimate the chosen accepted-record error target. A few hundred easy examples cannot establish a 99.5% correctness guarantee for rare dangerous errors.

Use `schema.json` as the field reference, not as proof that an annotation is semantically correct. Gold values must be supported by spans, and browser/native offsets must agree. Keep a separate local log for unresolved annotation questions; never revise test labels merely to match a model's predictions.
