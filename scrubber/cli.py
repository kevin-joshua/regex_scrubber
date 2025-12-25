import json
import argparse
from .scrub import scrub_entry

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--in", dest="input", required=True)
    parser.add_argument("--out", dest="output", required=True)
    args = parser.parse_args()

    # FIX: Added encoding="utf-8" to both files
    with open(args.input, "r", encoding="utf-8") as fin, \
         open(args.output, "w", encoding="utf-8") as fout:
        for line in fin:
            if not line.strip(): continue
            entry = json.loads(line)
            result = scrub_entry(entry)
            # FIX: ensure_ascii=False keeps the emojis and apostrophes readable
            fout.write(json.dumps(result, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    main()