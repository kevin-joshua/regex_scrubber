from scrubber.scrub import scrub_entry

def test_steps_not_phone():
    entry = {
        "entry_id": "x",
        "text": "Steps today: 6234"
    }
    out = scrub_entry(entry)
    assert "PHONE" not in out["types_found"]
