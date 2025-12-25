from scrubber.scrub import scrub_entry

def test_gov_id_beats_phone():
    entry = {
        "entry_id": "x",
        "text": "Medicare number 2951 45821 3"
    }
    out = scrub_entry(entry)
    assert out["types_found"] == ["GOV_ID"]
