from typing import List
from .span import Span

PRIORITY = {
    "EMAIL": 1,
    "URL": 2,
    "GOV_ID": 3,
    "INSURANCE_ID": 4,
    "APPT_ID": 5,
    "PHONE": 6,
    "DOB": 7,
    "ADDRESS": 8,
    "PROVIDER": 9,
    "NAME": 10,
}




def overlaps(a: Span, b: Span) -> bool:
    return not (a.end <= b.start or b.end <= a.start)


def resolve(spans: List[Span]) -> List[Span]:
    spans = sorted(
        spans,
        key=lambda s: (PRIORITY.get(s.type, 99), -s.length())
    )

    accepted = []

    for span in spans:
        if any(overlaps(span, kept) for kept in accepted):
            continue
        accepted.append(span)

    return sorted(accepted, key=lambda s: s.start)
