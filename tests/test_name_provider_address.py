from scrubber.scrub import scrub_entry


def test_name_detection_simple():
    entry = {
        "entry_id": "t1",
        "text": "Met Dr. Kavita Rao today. Feeling better."
    }
    out = scrub_entry(entry)

    assert "NAME" in out["types_found"]
    assert "[NAME]" in out["scrubbed_text"]


def test_name_initial_lastname():
    entry = {
        "entry_id": "t2",
        "text": "Patient: S. Iyer reported mild pain."
    }
    out = scrub_entry(entry)

    assert "NAME" in out["types_found"]
    assert "[NAME]" in out["scrubbed_text"]


def test_provider_detection_clinic():
    entry = {
        "entry_id": "t3",
        "text": "Appointment booked at Monash Women’s Health Clinic."
    }
    out = scrub_entry(entry)

    assert "PROVIDER" in out["types_found"]
    assert "[PROVIDER]" in out["scrubbed_text"]


def test_provider_detection_lab():
    entry = {
        "entry_id": "t4",
        "text": "Invoice received from City Pathology Labs."
    }
    out = scrub_entry(entry)

    assert "PROVIDER" in out["types_found"]
    assert "[PROVIDER]" in out["scrubbed_text"]


def test_address_detection_full():
    entry = {
        "entry_id": "t5",
        "text": "Visited clinic at 22 Bloomfield Rd, Carlton VIC 3053."
    }
    out = scrub_entry(entry)

    assert "ADDRESS" in out["types_found"]
    assert "[ADDRESS]" in out["scrubbed_text"]


def test_address_detection_flat_format():
    entry = {
        "entry_id": "t6",
        "text": "Address update: Flat 4B, 77 Lakeview Street, Pune 411001."
    }
    out = scrub_entry(entry)

    assert "ADDRESS" in out["types_found"]
    assert "[ADDRESS]" in out["scrubbed_text"]


def test_no_false_positive_capitalized_phrase():
    entry = {
        "entry_id": "t7",
        "text": "Had Severe Back Pain after travel."
    }
    out = scrub_entry(entry)

    assert "NAME" not in out["types_found"]
    assert "PROVIDER" not in out["types_found"]
    assert "ADDRESS" not in out["types_found"]
