# PII Scrubber for Health Journaling Data

## Overview

This project implements a **deterministic, rule-based PII scrubber** for sensitive health journaling text.
The goal is to remove **personally identifying or linkable information** while **preserving health meaning** and ensuring **auditable, reproducible behavior**.

The scrubber processes free-text entries and outputs:

* scrubbed text with placeholders
* detected spans with offsets and confidence
* a list of detected PII types

The system is intentionally **not ML-based** to guarantee predictability and explainability.

---

## Supported Sensitive Types

The scrubber detects and replaces the following minimum required sensitive types:

* **NAME** – patient, clinician, or partner names
* **PROVIDER** – named clinics, hospitals, labs, IVF centers
* **ADDRESS** – street-level addresses, including unit/flat numbers
* **EMAIL**
* **PHONE**
* **DOB**
* **APPT_ID**
* **INSURANCE_ID**
* **GOV_ID** (Aadhaar-style, SSN-style, Medicare-style)

Additionally supported:

* **URL** (treated as linkable identifiers)

---

## Detection Philosophy

### Deterministic and Conservative

The scrubber favors **precision over recall**:

* It avoids over-scrubbing generic or descriptive health terms
* It only scrubs identifiers when there is strong structural evidence

This matches the prompt’s instruction to **preserve health meaning** and avoid masking non-identifiers.

---

## NAME Detection Logic

Name detection was the most sensitive component and is intentionally constrained.

### What is scrubbed as NAME

A span is classified as `NAME` if **any** of the following patterns match:

1. **Title-anchored names**

   * Examples:
     `Dr Neha`, `Dr. Anna Lee`, `Partner Rohan`
2. **Multi-token names**

   * Examples:
     `Neha Sharma`, `Anna Lee`
3. **Initial + last name**

   * Example:
     `S. Iyer`

### What is NOT scrubbed as NAME

* Bare single capitalized words without context
  (`Neha`, `Medicare`, `Monday`)
* Capitalized medical descriptors
  (`Severe Back Pain`, `Lower Abdominal Pain`)
* Provider names (handled separately)

### False-Positive Protection

To prevent common errors:

* Single-token matches are guarded with **negative lookahead** to block verb phrases
  (e.g., `Met`, `Saw`, `Visited`)
* Medical/descriptive vocabulary is explicitly excluded
* Overlapping spans are resolved so **only the largest valid name span survives**

This prevents partial leaks like `[NAME] Rao` or `[NAME] Lee`.

---

## PROVIDER Detection Logic

Providers are detected using **keyword-anchored proper noun phrases**, such as:

* Clinic
* Hospital
* Labs
* IVF
* Pathology
* Health Centre

### Key Design Choice

The **entire provider name is scrubbed atomically**, including leading identifiers:

Example:

```
Monash Women’s Health Clinic
→ [PROVIDER]
```

This avoids leaving linkable fragments like “Monash” in the text.

Provider spans take precedence over NAME spans when overlaps occur.

---

## ADDRESS Detection Logic

Addresses are scrubbed as **single atomic spans**, including:

* Unit / flat numbers
* Street names
* City / suburb
* State and postal codes

Examples:

```
Flat 4B, 77 Lakeview Street, Pune 411001
22 Bloomfield Rd, Carlton VIC 3053
```

Both are fully replaced with `[ADDRESS]`.

This prevents leaving linkable fragments such as unit numbers outside the placeholder.

---

## Government and Insurance IDs

`GOV_ID` is a normalized category covering multiple country-specific formats:

* Aadhaar-style: `XXXX XXXX XXXX`
* SSN-style: `XXX-XX-XXXX`
* Medicare-style: `XXXX XXXXX X`

All are intentionally mapped to the same placeholder to avoid leaking country-specific semantics.

`INSURANCE_ID` is detected via alphanumeric policy formats.

---

## URL Handling

URLs are treated as **linkable identifiers** and replaced with `[URL]`.

This includes:

* Video consult links
* Booking URLs
* Meeting IDs embedded in URLs

---

## Overlap Resolution

When multiple detectors produce overlapping spans:

Priority order (highest → lowest):

1. GOV_ID
2. INSURANCE_ID
3. APPT_ID
4. EMAIL
5. PHONE
6. DOB
7. ADDRESS
8. PROVIDER
9. NAME

This ensures:

* Providers override partial name matches
* IDs override numeric false positives
* Names are never partially scrubbed

---

## Offsets and Auditability

* All `start` and `end` offsets refer to the **original input text**
* The original text is **never mutated** before span calculation
* Normalization (e.g., smart quotes) is used **only for matching**, not replacement

This guarantees traceability and audit correctness.

---

## Known Limitations

These are intentional tradeoffs:

* Single bare names without anchors are not scrubbed
  (to avoid false positives)
* Generic phrases like “therapy session” are not treated as providers
* Educational institutions (e.g., schools) may be scrubbed conservatively as providers

These behaviors are documented and adjustable based on downstream policy requirements.

---

## Testing

The project includes pytest coverage for:

* Positive detections (NAME, PROVIDER, ADDRESS, GOV_ID)
* False positives (capitalized phrases, step counts, battery percentages)
* Overlap resolution correctness
* Offset integrity

All tests must pass before regenerating scrubbed outputs.

---

## Summary

This scrubber prioritizes:

* Privacy safety
* Deterministic behavior
* Minimal health meaning loss
* Audit transparency

The design intentionally avoids heuristic creep and regex overreach, making it suitable for privacy-sensitive health journaling workflows.

---

