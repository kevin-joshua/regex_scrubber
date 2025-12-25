import re
from typing import List
from .span import Span

EMAIL_RE = re.compile(
    r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b'
)

PHONE_RE = re.compile(
    r'''
    (?<!\d)
    (?:\+?\d{1,3}[\s-]?)?
    (?:\(?\d{2,4}\)?[\s-]?)?
    \d{3,4}[\s-]?\d{3,4}
    (?!\d)
    ''',
    re.VERBOSE
)

DOB_RE = re.compile(
    r'\b(?:DOB[:\s]*)?\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
    re.IGNORECASE
)

# Aadhaar-style (India)
AADHAAR_RE = re.compile(
    r'\b\d{4}\s\d{4}\s\d{4}\b'
)

# SSN-style (US)
SSN_RE = re.compile(
    r'\b\d{3}-\d{2}-\d{4}\b'
)

# Medicare-style (Australia)
MEDICARE_RE = re.compile(
    r'\b\d{4}\s\d{5}\s\d\b'
)

APPT_ID_RE = re.compile(
    r'\b(?:APPT|BKG|INV)[-_]?\d+\b',
    re.IGNORECASE
)

NAME_RE = re.compile(
    r'''
    \b
    (?:
        # 1. Matches titles (Dr/Dr./Partner/Patient:) + one or more capitalized names
        (?:Dr\.?|Partner|Patient:)\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*
        |
        # 2. Matches Initial + last name (e.g., S. Iyer)
        [A-Z]\.\s*[A-Z][a-z]+
        |
        # 3. Matches Standard First + Last (e.g., Anna Lee)
        # Use negative lookbehind to avoid matching after common verbs
        (?<!\w)(?!(?:Met|Saw|Called|Visited|Spoke|Picked)\s)[A-Z][a-z]+\s+[A-Z][a-z]+
    )
    \b
    ''',
    re.VERBOSE
)







PROVIDER_KEYWORDS = [
    "Clinic", "Hospital", "IVF", "Fertility",
    "Labs", "Laboratory", "Pathology",
    "Health", "Medical", "Primary"
]

PROVIDER_RE = re.compile(
    rf'''
    \b
    (?:                                  
        (?:[A-Z][a-z]+(?:[’']s)?\s+)+
    )
    (?:{'|'.join(PROVIDER_KEYWORDS)})    
    \b
    ''',
    re.VERBOSE
)




ADDRESS_RE = re.compile(
    r'''
    \b
    (?:
        (?:Flat|Unit|Apt|Apartment)\s*\d+[A-Za-z]?,?\s+
        \d+\s+
        (?:[A-Z][a-z]+(?:\s+)?)+
        (?:Street|St|Road|Rd|Lane|Ln|Avenue|Ave)
        (?:,?\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)*
        (?:,?\s+[A-Z]{2,3})?
        (?:\s+\d{4,6})?
        |
        \d+\s+
        (?:[A-Z][a-z]+(?:\s+)?)+
        (?:Street|St|Road|Rd|Lane|Ln|Avenue|Ave)
        (?:,?\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)*
        (?:,?\s+[A-Z]{2,3})?
        (?:\s+\d{4,6})?
    )
    \b
    ''',
    re.VERBOSE
)





INSURANCE_RE = re.compile(
    r'''
    \b
    (?:Insurance\s+(?:policy\s+)?ID\s+)?
    [A-Z]{2,10}-[A-Z]{2,10}-\d+
    \b
    ''',
    re.VERBOSE | re.IGNORECASE
)


SSN_RE = re.compile(
    r'\b\d{3}-\d{2}-\d{4}\b'
)

URL_RE = re.compile(
    r'https?://[^\s]+'
)


def detect_email(text: str) -> List[Span]:
    return [
        Span("EMAIL", m.start(), m.end(), 0.95)
        for m in EMAIL_RE.finditer(text)
    ]


def detect_phone(text: str) -> List[Span]:
    spans = []
    for m in PHONE_RE.finditer(text):
        raw = m.group()
        digit_count = sum(c.isdigit() for c in raw)

        # heuristic to avoid steps, battery %, locker codes
        if digit_count < 8:
            continue

        spans.append(Span("PHONE", m.start(), m.end(), 0.85))
    return spans


def detect_dob(text: str) -> List[Span]:
    return [
        Span("DOB", m.start(), m.end(), 0.9)
        for m in DOB_RE.finditer(text)
    ]


def detect_gov_id(text: str) -> List[Span]:
    spans = []

    for m in AADHAAR_RE.finditer(text):
        spans.append(Span("GOV_ID", m.start(), m.end(), 0.9))

    for m in SSN_RE.finditer(text):
        spans.append(Span("GOV_ID", m.start(), m.end(), 0.95))

    for m in MEDICARE_RE.finditer(text):
        spans.append(Span("GOV_ID", m.start(), m.end(), 0.85))

    return spans


def detect_appt_id(text: str) -> List[Span]:
    return [
        Span("APPT_ID", m.start(), m.end(), 0.9)
        for m in APPT_ID_RE.finditer(text)
    ]

# issue  in detecting names so adding non names

VERB_BLACKLIST = {
    "Met", "Saw", "Called", "Visited", "Spoke", "Picked"
}

COMMON_NON_NAMES = {
    "Back", "Pain", "Severe", "Mild", "Heavy",
    "Lower", "Upper", "Pelvic", "Abdominal",
    "Headache", "Migraine", "Fatigue", "Anxiety",
    "Stress", "Cramps", "Bloating"
}


def detect_name(text: str) -> List[Span]:
    spans = []
    for m in NAME_RE.finditer(text):
        candidate = m.group()
        words = candidate.replace(".", "").split()

        # skip verb-start false positives
        if words[0] in VERB_BLACKLIST:
            continue
        
        # Do not treat provider phrases as person names
        if any(k in candidate for k in PROVIDER_KEYWORDS):
            continue

        # skip medical / descriptive phrases
        non_name_hits = sum(1 for w in words if w in COMMON_NON_NAMES)
        if non_name_hits >= len(words) - 1:
            continue

        spans.append(
            Span("NAME", m.start(), m.end(), 0.65)
        )
    return spans






def detect_provider(text: str) -> List[Span]:
    return [
        Span("PROVIDER", m.start(), m.end(), 0.75)
        for m in PROVIDER_RE.finditer(text)
    ]


def detect_address(text: str) -> List[Span]:
    return [
        Span("ADDRESS", m.start(), m.end(), 0.8)
        for m in ADDRESS_RE.finditer(text)
    ]

def detect_insurance_id(text: str) -> List[Span]:
    return [
        Span("INSURANCE_ID", m.start(), m.end(), 0.9)
        for m in INSURANCE_RE.finditer(text)
    ]

def detect_ssn_gov_id(text: str) -> List[Span]:
    return [
        Span("GOV_ID", m.start(), m.end(), 0.95)
        for m in SSN_RE.finditer(text)
    ]

def detect_url(text: str) -> List[Span]:
    return [
        Span("URL", m.start(), m.end(), 0.9)
        for m in URL_RE.finditer(text)
    ]


def detect_all(text: str) -> List[Span]:
    spans = []
    spans.extend(detect_email(text))
    spans.extend(detect_phone(text))
    spans.extend(detect_dob(text))
    spans.extend(detect_gov_id(text))
    spans.extend(detect_appt_id(text))
    spans.extend(detect_name(text))
    spans.extend(detect_provider(text))
    spans.extend(detect_address(text))
    spans.extend(detect_insurance_id(text))
    spans.extend(detect_ssn_gov_id(text))
    spans.extend(detect_url(text))
    return spans
