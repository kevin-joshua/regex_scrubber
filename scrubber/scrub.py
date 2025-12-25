from typing import Dict, Any
from .detectors import detect_all
from .resolver import resolve


def scrub_entry(entry: Dict[str, str], version: str = "v1") -> Dict[str, Any]:
    text = entry["text"]
    spans = resolve(detect_all(text))

    scrubbed = []
    last = 0

    for span in spans:
        scrubbed.append(text[last:span.start])
        placeholder = f"[{span.type}]"

        # preserve spacing
        if span.start > 0 and text[span.start - 1].isalnum():
            placeholder = " " + placeholder
        scrubbed.append(placeholder)

        last = span.end

    scrubbed.append(text[last:])

    return {
        "entry_id": entry["entry_id"],
        "scrubbed_text": "".join(scrubbed),
        "detected_spans": [
            {
                "type": s.type,
                "start": s.start,
                "end": s.end,
                "confidence": s.confidence,
            }
            for s in spans
        ],
        "types_found": sorted({s.type for s in spans}),
        "scrubber_version": version,
    }
