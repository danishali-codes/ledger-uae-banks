# Ledger SMS events and extraction — v2

This release supports the broader SMS-understanding task: event type, direction/status, exact field extraction and unknown/review behavior. It is separate from the earlier 20,000-row spending-category prototype. No private messages, private templates or trained private weights are inputs to this generator.

Start with [SYSTEM_DESIGN.md](SYSTEM_DESIGN.md), then [DATASET_CARD.md](DATASET_CARD.md). Browse [release/messages.csv](release/messages.csv) in Excel or inspect [release/preview.jsonl](release/preview.jsonl) for complete annotations.

## Files

| File | Purpose |
|---|---|
| `release/messages.csv` | All 24,000 texts and readable event/field summaries; UTF-8 with BOM for Excel |
| `release/train.jsonl.gz` | 16,000 full training annotations |
| `release/validation.jsonl.gz` | 4,000 examples from held-out format families and merchants |
| `release/challenge.jsonl.gz` | 4,000 examples from a further held-out family/merchant partition; synthetic, not a real-world test |
| `release/*.bio.jsonl.gz` | Deterministic token offsets and BIO role labels, linked by message ID |
| `release/edge_cases.jsonl` | Hand-authored adversarial regression fixtures |
| `release/manifest.json` | Counts, seeds, split families, sources and SHA-256 checksums |
| `schema.json` / `schema.py` | Portable structural contract / stronger normalization and evidence checks |
| `ANNOTATION_GUIDE.md` | How to create a local real event/span benchmark |
| `evaluate.py` | Aggregate type/field/span/whole-record and abstention evaluation |

## Regenerate and check

From the repository root (Python 3.11+, standard library only for generation):

```powershell
python synth/events_v2/export_schema.py
python synth/events_v2/generate.py --rows 24000 --seed 20261129
python synth/events_v2/test_dataset.py
python synth/events_v2/audit_release.py
```

The gzip bytes are deterministic: timestamps and embedded filenames are removed. Tests cover all format families, numeric normalization, duplicate numeric values in different roles, null targets, Unicode/UTF-16 offsets, counterparty vs merchant, declined/OTP routing and hallucination penalties. The audit validates every record and BIO export and checks disjoint groups and file hashes.

Git attributes preserve exact release bytes, including newlines embedded in CSV message cells. Before publishing, `python synth/events_v2/audit_release.py --git-ref index` also checks the staged blobs against the manifest; `--git-ref HEAD` checks the committed release.

JSONL is the authoritative training format: identifiers remain strings, null is explicit, and spans retain evidence. Excel may reformat numeric-looking CSV identifiers or drop displayed trailing zeros. Multi-event CSV cells use ` | ` in event order; use JSONL for exact event/field relationships. Optional `jsonschema` installation adds declarative-schema checks to the always-run procedural audit.

Optional coarse baseline (requires the existing project's scikit-learn stack):

```powershell
python synth/events_v2/baseline.py
```

This baseline uses only `text` to predict the message type. No event/entity labels, split IDs, merchant provenance, source names or generation metadata enter its features. It is a synthetic sanity check; it does not train NER, establish real-world accuracy or create a deployable Android/browser bundle.

To read full annotations:

```python
import gzip, json
with gzip.open('synth/events_v2/release/train.jsonl.gz', 'rt', encoding='utf-8') as f:
    row = json.loads(next(f))
    text, events, spans = row['text'], row['events'], row['entities']
```

For private real evaluation, keep gold and predictions outside this repository and run:

```powershell
python synth/events_v2/evaluate.py --gold C:/local-evaluation/gold.jsonl --predictions C:/local-evaluation/predictions.jsonl
```

The example paths above are placeholders, not existing files. The evaluator prints aggregate metrics only. Do not turn synthetic challenge scores into claims about real incoming messages.
